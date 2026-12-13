# MDP-M1d-B12 — Graph rules, constraints and finite expansion mathematics

2026-12-13 | Research only | Parent c8eede146a86b9b4b21943a4d1aaf6f5d6eef3be | Frozen main 2c308643cd677ac554170c102f4c5d2613e09b21. Stage1 read-only. No qualification, official OI or production change.

## Evidence

- M1A-M-0082: [SG05-three-pass-reconciliation.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG05-three-pass-reconciliation.md), 1–122 full substantive reconciliation, blob c9efc1b7ef6c3f7dff20d5dec61c9098d45633f8
- M1A-M-0172: [R6-SG_SG05_Pass1.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/supplemental-research/R6-SG/SG05/R6-SG_SG05_Pass1.md), 23–74 selected mathematical sections and experiments, blob b8363e1761b19c666291df4d5110575843d6ec71
- M1A-M-0173: [R6-SG_SG05_Pass2.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/supplemental-research/R6-SG/SG05/R6-SG_SG05_Pass2.md), 15–62 selected mathematical sections and experiments, blob e89fb74cee0574afb08b4444710764969b827274
- M1A-M-0174: [R6-SG_SG05_Pass3.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/supplemental-research/R6-SG/SG05/R6-SG_SG05_Pass3.md), 20–84 selected mathematical sections and experiments, blob 2e13427542e236f77671ffa2da7279b124f82cbf
- M1A-M-0092: [MF-formal-candidates.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/primary-examination/MF-formal-candidates.md), MF-A-0137–0144 setting, statement, relations, limits; other links existence only, blob 41ca05c7a142d17480a1e364ac36058201551842

Historical SG05 P1/P2/P3 2,229/38,519/25,158 assertions (65,906 dependent checks). Fixed complete named D={a,b}, 14 possible atoms, 12 named families, maximum six templates, no fresh individuals. P2 1,920 restorability configurations,7,680 raw/normalized comparisons. P3 main 7,680 configurations:3,128 reachable,1,384 unreachable,3,168 initial inconsistent; all 8,361 receipts:3,512/1,473/3,376 respectively. Historical 39 named mutation rejections, largest cover64, longest positive path2, maximum ticks513. No fresh replay or primary reread. Do not sum SG-R05 as SG05 evidence. All21+7 MF and21+7 OI crosswalk rows checked for unique keys and canonical identifier existence, not qualification.

## Reuse

- MF-A-0137 — Fixed-trigger restorability is decided at the least named relational closure: Selected canonical statement and matching SG05 research; PENDING.
- MF-A-0138 — Range-restricted positive constraint satisfaction via diagnostic closure equality: Selected canonical statement and matching SG05 research; PENDING.
- MF-A-0139 — Head splitting preserves positive closure but can destroy gated evolution reachability: Selected canonical statement and matching SG05 research; PENDING.
- MF-A-0140 — Saturated-state quotient preserves admissible positive RE reachability: Selected canonical statement and matching SG05 research; PENDING.
- MF-A-0141 — Exact positive paths and goal-free covers characterize finite saturated evolution decisions: Selected canonical statement and matching SG05 research; PENDING.
- MF-A-0142 — Cuts-only forest pruning preserves value and reversible reduction reaches Boolean normal forms: Supplementary B10 reconciliation: existing SG-R05 Alpha record; not new SG05 mathematics; PENDING.
- MF-A-0143 — Cuts-only directed entailment completeness requires a false-premise branch: Supplementary B10 reconciliation: existing SG-R05 Alpha record; not new SG05 mathematics; PENDING.
- MF-A-0144 — Canonical alternating-path witness need not survive admissible Alpha erasure: Supplementary B10 reconciliation: existing SG-R05 Alpha record; not new SG05 mathematics; PENDING.

Supplementary correction to B10: 0142 corresponds to B10-01/03,0143 to B10-04,0144 to B10-05. Earlier Alpha ledger unchanged; no new Alpha items here. These three are distinct reuse decisions, not new canonical allocations. Existing links outside 0137–0144 are existence-only.

## Local intake

### MDP-S-B12-01 — Grounding scope and the empty binding

Source M1A-M-0172, lines 25–27,49–51.

For finite D and a rule with b distinct body variables, there are |D|^b total substitutions before matching. Repeated argument occurrences of the same variable share one value. An empty variable set has one empty substitution; a ground body is enabled iff its atoms are contained in the state. Every head variable must be bound by the body in this profile. A grouped head is one set of atoms instantiated by the same binding.

Limits: Scoped counting reconstruction. Grounding may be exponential in b; no general typed graph projection or occurrence multiplicity claim. Empty head refused by historical grammar, not a logical impossibility.

Related: MF-A-0019, MF-A-0039, MF-A-0116, MF-A-0122, MF-A-0136. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B12-02 — Closure invariance on the derivable interval

Source M1A-M-0173, lines 17–25.

Let L=L_R on the fixed finite universe. If F⊆G⊆L(F), monotonicity and idempotence give L(F)⊆L(G)⊆L(L(F))=L(F), so equality holds. This interval property does not require G itself be derivable by indivisible grouped firings. Example F=∅, one empty-body grouped head {a,b}: G={a} lies in interval but is not a raw reachable state.

Limits: New scoped strengthening of the reported reachable-state corollary; not a raw state reachability test. No deletion, changing rules, or authorization.

Related: MF-A-0002, MF-A-0042, MF-A-0137, MF-A-0140. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B12-03 — Fixed-trigger restoration versus global consistency

Source M1A-M-0173, lines 23–25.

For a positive violation at reachable G, retain the same trigger binding throughout. It is restorable iff that binding has an extension in L_R(F). Restoration of one violation does not imply global consistency: F={A(a)}, R={A→B}, constraints A⇒B and B⇒C. First violation is restored but closure violates B⇒C. If authorized B→C is added, every reachable violation is restorable.

Limits: Reuse 0137. Fixed named additive profile only; no core transport, arbitrary existential witness creation or rule authorization from constraint.

Related: MF-A-0137, MF-A-0123, MF-A-0124. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B12-04 — Diagnostic closure equality and non-authoritative consequences

Source M1A-M-0173, lines 27–29.

For positive range-restricted constraints K with no new head variables, X=L_R(F) satisfies K iff L_{R∪K}(F)=X. E.g. F={A(a)}, R={B→C}, K={A⇒B}: diagnostic difference {B(a),C(a)} includes a downstream consequence, not two independently authorized repairs. No inference of minimal repair from the difference.

Limits: Reuse 0138; diagnostic rule copy not evidence authority. Excludes existential obligations with new variables and negative constraints.

Related: MF-A-0138, MF-A-0052, MF-A-0042. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B12-05 — Existential obligation is not universal ground head

Source M1A-M-0173, lines 27–29.

On D={a,b}, state A(a),R(a,a), positive constraint A(x)⇒∃y R(x,y) holds, but requiring every grounded y conclusion additionally demands R(a,b). A trigger binding has one or more extension witnesses, not a requirement to materialize all candidate witnesses. One positive witness can establish satisfaction for a fixed trigger; universal trigger coverage remains necessary.

Limits: No fresh individuals, general chase, arbitrary constraint-to-rule translation or repair authority. Existing D complete only within declared model.

Related: MF-A-0122, MF-A-0124, MF-A-0137, MF-A-0138. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B12-06 — Grouped inference equality versus gated evolution

Source M1A-M-0172, lines 41–43.

Splitting each grouped head H into singleton rules with unchanged body preserves the simultaneous inflationary consequence operator and hence least closure. Under raw gate A⇒B and B⇒A, seed {C(a)}, grouped C→A∧B reaches valid joint state; split C→A and C→B each fail initial gate. With separate authorized inference A→B, saturated gate admits C→A, demonstrating different declared operation.

Limits: Reuse 0139; no atomic database transaction or actual remediation proof. Preserve shared binding, complete head and gate.

Related: MF-A-0139, MF-A-0122, MF-A-0092. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B12-07 — Saturation quotient step lifting and history loss

Source M1A-M-0173, lines 35–37.

For raw R-prefix P with L(P)=X, P⊆X and X⊆L(P∪h) imply L(P∪h)=L(X∪h). Enabled raw E body remains enabled at X. Conversely derive X first and then apply the selected E instance. Thus normalized path can be lifted existentially under closure-gated semantics. Closure-stutters may be removed for state reachability, not for counts or costs: if R already derives B from A, E:A→B may add B from raw {A} yet be a normalized self-loop.

Limits: Reuse 0140. No cost-preserving bisimulation, raw-state exact enumeration or history-sensitive gates. No nonmonotone bodies, deletions or fresh witnesses.

Related: MF-A-0140, MF-A-0137, MF-A-0057. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B12-08 — Negative-only endpoint safety versus positive gates

Source M1A-M-0173, lines 39–41.

For an additive chain X0⊆⋯⊆Xn, existence of a forbidden positive pattern in Xi implies existence at Xn via the same substitution. Hence final satisfaction of all negative constraints implies all earlier states satisfy them. Positive obligations may activate with new triggers: adding A(a) before B(a) violates A⇒B only at intermediate boundary.

Limits: Same fixed domain, vocabulary and constraint inventory; not proof of action legality, authorization, search completeness or nonmonotone path safety.

Related: MF-A-0137, MF-A-0124, MF-A-0139. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B12-09 — Exact closure certificate and unsupported supersets

Source M1A-M-0174, lines 28–30.

A sound productive replay from F establishes S⊆L(F); a complete grounding check with F⊆S and S closed establishes L(F)⊆S. Both are needed for exact closure. With F={A}, R={A→B,B→C}, {A,B} is derivable but unsaturated; {A,B,C,D} (D unsupported) is closed but not derivable. Neither is exact least closure.

Limits: Reuse 0042/0135; independent complete grounded inventory needed, not producer-supplied enabled list. No new general fixpoint theorem.

Related: MF-A-0042, MF-A-0135, MF-A-0141. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B12-10 — Positive path and initial-admission boundary

Source M1A-M-0174, lines 32–44.

For consistent X0, a zero-step path certifies reachability iff q(X0) is true. If C(X0) false, even q(X0)=true does not establish an admitted path. For positive path receipts, every productive grouped E step requires exact binding, complete delta, saturation and C at successor, then final goal witness. A valid path establishes possibility, not authority to enact it.

Limits: Reuse 0141; initial inconsistency distinct, no arbitrary repair permission or optimum path proof.

Related: MF-A-0141, MF-A-0140, MF-A-0135. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B12-11 — Goal-free inductive cover versus exact reachable set

Source M1A-M-0174, lines 36–46.

For finite normalized states V, K⊆V containing X0, goal-free, successor-closed proves Reach(X0)⊆K and goal unreachability. Converse existence follows by choosing exact reachable set when goal unreachable. For R empty, F={A(a)}, E:A(x)→B(x), q=C(a), K0={{A(a)},{A(a),B(a)}}; K1=K0∪{{A(a),B(a),B(b)}} is also valid cover, not exact count. To certify exact census require a valid path to every member as well.

Limits: Reuse 0141/0094 and earlier B07 exact-census distinction. Cover can be larger than reachable set, no minimality or general FOL negation.

Related: MF-A-0141, MF-A-0094, MF-A-0036. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B12-12 — All-instance successor coverage versus one action per template

Source M1A-M-0174, lines 36–44,58.

For D={a,b}, R empty, F={A(a),A(b)}, E:A(x)→B(x), no constraints, goal B(b), checking only grounding x=a can admit a false negative cover K={F,F∪{B(a)}}. Grounding x=b is enabled and reaches goal, violating consecution. A submitted list of edges or one representative binding per rule cannot certify coverage.

Limits: New scoped counterexample; no assertion historical checker has this flaw. Require independently complete binding enumeration and verified rejection of inadmissible successors.

Related: MF-A-0141, MF-A-0117, MF-A-0019. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B12-13 — Independent actions, exponential state sets and short paths

Source M1A-M-0174, lines 52–54.

k independently enabled empty-body ground actions adding distinct atoms not initially present, no inference or constraints: every subset of k atoms is reachable, exactly 2^k states; a shortest path to a subset of size s needs s productive actions. Every explicit exact census, and every explicit cover containing all states, has at least 2^k entries in this example. A symbolic cover can describe the invariant without enumerating all states.

Limits: Historical k=6 cover64. Scoped count, no lower bound for arbitrary symbolic proof languages. Productive path cap not total execution bound; no backend competition.

Related: MF-A-0141, MF-A-0140, MF-A-0025. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B12-14 — Verdict separation and exact-instance digest

Source M1A-M-0174, lines 48–50,62,84.

Keep verified reachable, verified unreachable, verified initial inconsistency, rejected receipt and budget unknown distinct. A deterministic serialized-instance digest can bind a receipt to the declared instance if trusted expected digest is fixed; it does not establish external source truth or authentication. Byte cap and step/tick counters do not bound unmetered parsing, grounding, hashing or generator memory.

Limits: Historical restricted JSON contract; no cryptographic security, full resource enforcement or production admission.

Related: MF-A-0135, MF-A-0141, MF-A-0025, MF-A-0062. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B12-15 — Finite expansion and symbolic negative-proof profile

Source M1A-M-0173, lines 47–49.

Preserve source-reported complexity boundaries: bounded arity/range restriction SR NP-complete, SRC consistency/deduction Π2^P-complete, SEC/SREC Σ3^P-complete; negative-only SRC consistency coNP-complete, deduction DP-complete, SEC/SREC Σ2^P-complete. Finite expansion separately does not guarantee combined unrestricted evolution decidability. Compact symbolic invariant must independently prove initiation, consecution and goal exclusion over declared states.

Limits: Deferred general core/chase, hardness reductions, source figure collation and symbolic certificate language. Source p457 prose discrepancy preserved; not author-confirmed correction or proof of classes for fixed 14-atom model.

Related: MF-A-0123, MF-A-0124, MF-A-0141. DEFERRED_WITH_TRIGGER; PENDING.

### MDP-S-B12-16 — Quotient applicability beyond fixed positive profiles

Source M1A-M-0173, lines 35–37.

If a transition guard observes raw absence of B and R derives B from A, F={A} and G={A,B} have equal R-closure but raw guard ¬B differs. Thus equality of closure does not suffice for arbitrary raw-state observations or history-dependent policy. Need independently proven transition/observation congruence before extending the quotient.

Limits: Deferred nonmonotone, deletion, cost/history and actual graph-core/adapter transport; example intentionally outside admitted SG05 profile.

Related: MF-A-0140, MF-A-0004, MF-A-0057. DEFERRED_WITH_TRIGGER; PENDING.

## Residuals

- M1A-M-0082 28–79: B10 supplementary reconciliation: 0142–0144 explicitly checked here, related B10-01/03,04,05 respectively. No new Alpha groups or retroactive modification of B10. SG-R05 lineage separate.
- M1A-M-0082 76–79,87–114: Preserve SG-R07 p457 coNP/DP wording discrepancy, figure/raw collation and full hardness proof open. SG-R05 native proof residual unchanged. No author-confirmed errata.
- M1A-M-0173 55–61: Historical fixed 14 atoms, 12 named families, ≤6 templates, 1920 restorability configurations and 7680 evolution comparisons. Shared compiler/schema; no independent qualification.
- M1A-M-0174 50–62,84: Historical 8361 receipts, 39 mutation rejects, 5 malformed problem controls, largest cover64, longest path2, max checker ticks513 not wall time. Shared assumptions, incomplete resource accounting and actual adapter correspondence.
- M1A-M-0082 118: SG-R08 supplied 1998 CSI-R9822 report, not verified identical to final 1999 handbook chapter. Readiness only, B13 to examine SG06 historical reports.

## Coverage

16 provisional groups,14 queued,2 deferred; G129+L129+S169=427. 99 source IDs with reading (51 full for intake,48 partial),73 unread semantic texts,51 linked evidence deferred. 106 cross-routed and239 graph residuals unchanged. SG-P04 zero unread queued texts, not exhaustive closure. All169 atomic/452 historical unchanged. Next B13 SG-P05. [Ledger](M1d-B12-semantic-items.json).
