# S03-I — Corcoran's distinctions as a semantic contract (revision 2)

**Status:** deferred research/initiation annex to S03, not a new independent milestone. Dependencies S01/S02/S08 core. No production changes. Read this before freezing S01 and S03 contracts. 

## Source and reading boundary

John Corcoran, *Meanings of Implication*, Diálogos 9(24), 1973, pp.59–76 ([bibliographic record](https://philarchive.org/rec/CORMOI)); reprinted in R. I. G. Hughes (ed.), *A Philosophical Companion to First-Order Logic*, Hackett, 1993 ([author-uploaded full-text HTML transcription](https://www.researchgate.net/publication/262524913_Meanings_of_implication)). Examined §§1–3, 5–8, selected §4 discussion and summary; OCR ambiguities resolved against summary where possible. Original PDF inaccessible; no page-image verification. The author's 2012 note with Donhauser, [Implications of implication](https://www.academia.edu/10315087/Implications_of_implication_Bulletin_of_Symbolic_Logic_18_2012_147_8), abstract, confirms reprint and is complementary, not another edition. Corcoran is distinguishing uses, not offering a single new calculus. His historical interpretations and unrestricted account of consequence/deducibility are not automatically modern first-order completeness theorems.

## Source distinctions and engineering consequences

The first twelve senses arise from three bases (material truth-functional conditional, logical consequence, deducibility), each with or without a tacit background premise, each with or without truth presupposition on the implying statement (§§1–6, summary). §7 further examines formal implication, fixed-domain substitutional consequence, varying-domain model consequence, Bolzano's relative implication and two grounding relations. Avoid a falsely definitive numbered list of thirteen: the abstract counts thirteen but summary counts twelve before further refinements; record the author's named distinctions and grouping rather than force all discussed relations into thirteen mutually exclusive labels.

| Base sense | Modern engineering notation (declared profile) | Obligation |
|---|---|---|
| Material, §1 | v(A→B) | valuation and context; true when A false or B true, no proof of dependency |
| Logical, §2 | Γ ⊨ B | every admissible model of Γ satisfies B; specify language, domain/model class; countermodel if not |
| Deducibility, §3 | Γ ⊢_R B | existence of a derivation in explicit calculus R; distinguish actual checked proof and search status |
| Enthymematic, §5 | combine A with C before applying selected base relation | explicit background C, provenance, scope, and status; never silently insert C |
| Truth-presupposing, §6 | A true AND chosen relation holds (with background if applicable) | establish truth/support of premises independently; valid reasoning from an unverified assumption is conditional, not factual |
| Formal, §7 | ∀x (A(x)→B(x)) | identify varied symbols, quantifiers and interpretation; no existential witness follows by default |
| Fixed-domain vs varying-domain, §7 | entailment in a specified model family | distinguish proof across all finite test structures from unrestricted consequence |
| Relative implication, §7 | uniform admissible substitutions for declared symbol set S | typed substitution, fixed/varying symbols, scope and capture avoidance |
| Ground-consequence vs ground-judgment, §7 | explanatory ground vs evidence for judgment | separate directed relation profiles; direction may reverse; do not identify evidence with cause |
| Use/mention, §8 | expression/statement vs name/representation vs metalogical assertion | typed identity and level; natural language surface form is not a semantic classifier |
| Counterfactual, §9 and summary | separately specified intervention/possible-world semantics | no reduction to material conditional; defer actual counterfactual reasoning |

Corcoran's §4 diagnoses a particularly useful error: deriving B from A plus A→B does not establish derivability from A alone. His §3–4 distinction between validity and obtaining a proof motivates separate semantic, proof-existence, search and proof-check axes. In a sound and complete classical first-order calculus, semantic consequence and formal derivability agree extensionally for the relevant language and model semantics; bounded searches may still not return a proof. This modern qualification is ours, not a claim that Corcoran's broader philosophical notions are identical. In classical semantics an inconsistent premise set entails everything vacuously; our initial operational profile requires consistency/grounded scope for factual admission and quarantines conflict. This is an admission restriction, not a change to classical consequence.

## Proposed contract: implication is a proposition about a relation, not merely an edge

Use typed reified records referencing existing canonical graph entities: proposition ID and language/level; ordered or set-valued premise IDs as appropriate; explicit background context IDs; conclusion; relation kind; interpretation/profile/version and admissible model domain; fixed/varied symbols and substitutions; claim origin; support for premises/context; checked proof/countermodel or observation IDs; search status and resource bound; freshness and authorization. A generic carrier edge MAY index one record; it cannot encode the full semantics alone. Reuse OI-15 R4 and R9, ADR-036 obligations/receipts and existing graph model; do not add duplicate proof ledger. Keep an inference attempt (activity), an implication (relation), a proof artifact (witness), a belief in a proposition and a factual acceptance decision distinct. Conjunctive premise sets must not be reduced to independently sufficient binary edges. No automatic transitivity across relation types, contexts or profile revisions. Same-profile logical consequence composes by cut under appropriate hypotheses; evidence, causation and abduction do not inherit that law.

For science: if K is invertible and Ku=f, u=K⁻¹f; Ku=f alone does not entail existence of K⁻¹. A singular K with a consistent f gives a countermodel to invertibility. A proof conditional on invertibility does not establish the actual assembled matrix is invertible. For software: an IMPORTS path, a successful test, and a checked theorem about a specification are distinct evidence; none independently establishes runtime behavior or repository-wide safety. The thermometer-style reversal motivates separate explanatory and observational relations (not an inference of causal structure from graph adjacency).

## Finite pilot I1–I3 (within S03, no new programme)

I1: freeze relation-kind/profile matrix and independent expected outcomes; parse four propositional variables max, explicit valuations and finite model enumeration (16 valuations maximum). Evaluate 12 predeclared argument cases (material-only, consequence, context-dependent, conjunctive premise, false premise, true but unrelated consequent, explicit countermodel, proof absent vs timeout, proof for wrong theorem, mixed relation composition, inconsistent premises, missing background). Add 8 fixed substitution/use-mention/factual/causal-direction controls; total 20 cases. A finite countermodel refutes a universally quantified classical claim if admissible; passing only bounded models does not prove general FOL entailment.
I2: one finite positive Horn rule profile and independently checked proof applications, no general counterfactual calculus or unbounded proof search. Reuse S03's existing graph fixtures, no expansion to arbitrary natural language. Check separate relation validity, actual proof, premise admission, and result status. At most two candidate schemas and two review rounds within shared cap.
I3: one software and one science mapping (reuse S11 cases) and one LLM typed proposal check (reuse S09). Must reject or explicitly leave unknown every unlicensed promotion, hidden premise, unsupported cross-kind path and stale witness. Record what follows given assumptions vs what is supported as actual fact; no policy authority change. Close with contract/mapping/fixture manifest and terminal disposition. If a valid profile cannot be selected, record BLOCKED; no expanding into full modal/relevance/causal logics. No implementation or tests executed by this review.

## Revision 3 — uploaded corpus pre-review refinement

Original U01 is now available: pp.74–75 summary verifies twelve senses plus additional refinements; first spread U02 reprint note cites Diálogos 25, PhilArchive 9(24), unresolved issue discrepancy. Prior access caveat superseded for original; full critical appraisal and reprint collation still pending. U09 same-form counterargument; U07 truth-vs-consequence preservation (abstract). U20 contrequence signed negations, aduction distinct from abduction. Preserve I1/I2/I3 and 20-case cap; substitute cases as described in pre-review protocol.

See [source register](Source-register.md) and [pre-review protocol](Pre-review-R3.md) for precise reading scope and termination. These are proposed research requirements, not results of full review.

## Revision 4 — second-pass discriminators

U01 §§1–4 and summary read directly. Use independent p,q to distinguish tautological disjunction of material conditionals from independence and uncompleted search. U07 fixed intended model truth preservation not all-model consequence. U03 §9 implicature not logical implication. Keep historical claims and modern completeness qualification distinct.

See [durable second-pass analysis](Source-review-R4.md) for precise source and scope. No added implementation or acceptance claim.

## S03-I/I1 research disposition — 2026-12-09
[I1-LR1](S03-I-I1-LR1-implication-and-consequence.md) ACCEPTED_WITHIN_SCOPE; three R5 core sources, LS2/4/5/8/9, relation-kind matrix, twenty bounded reference cases passed, eight new PENDING MF candidates (38 total), 452 historical groups unchanged. I1 phase closed only, S03 and full S03-I annex not complete; I2 shares S03 fixtures, I3 shares S09/S11. Next S03/I2 upon owner continuation. No additional reading unit, production code, independent proof qualification, S00 or implementation. Prior status wording historical.

## S03/I2 research disposition — 2026-12-09
[S03/I2-LR1](S03-I2-LR1-finite-positive-inference.md) ACCEPTED_WITHIN_SCOPE; two R5 core sources, LS2/4/5/8/9, one finite positive ground Horn research profile, 64 graph inventories +12 controls passed, eight new PENDING candidates (46 total), 452 historical groups unchanged. MF-A-0002 selected proof obligation, not independently qualified. S03 core/I2 closed; full S03-I annex still awaits I3 shared with S09/S11. Next S04 on owner continuation, then S07 before B2/B3. No new reading unit for I2, no implementation, S00 or official OI. Earlier status wording historical.


## SKG16 supplemental research cross-reference — 2026-12-09

Use SKG16 association as an explicit contrast to material implication, all-model consequence, epistemic hypothesis and explanatory abduction. A high conditional frequency or a chain of overlaps does not establish a deductive argument; P2 §1.5 denominator correction is statistical, not a logical implication result (MF-A-0088). Reuse S03-I/I1 distinctions, preserve I2 profile and I3 handoff.

[Canonical reconciliation](S06-S11-SKG16-supplement-reconciliation.md) §§2–7 maps all local keys to the existing MF register; [Pass 1](supplemental-research/SKG16/SKG_2016_LS2-LS4-LS5-LS8-LS9_pass1.md), [Pass 2](supplemental-research/SKG16/SKG_2016_LS2-LS4-LS5-LS8-LS9_pass2.md) and [Pass 3](supplemental-research/SKG16/SKG_2016_LS2-LS4-LS5-LS8-LS9_pass3.md) preserve the original evidence. Supplemental intake only: R5 core/caps and existing dispositions unchanged; no independent qualification, actual consumer verification, production implementation or new OI.


## S09 contribution to I3 — 2026-12-09
[S09-LR1](S09-LR1-llm-grounding-and-constrained-inference.md) supplies the bounded typed proposal/checker handoff: path-valid but wrong relation, missing conjunct, stale/wrong-scope evidence, conflict and cutoff distinguished. Deterministic mock only, no live calls, 24/24 checked outcomes; S11 must still establish its bounded domain-specific conditional/factual correspondence. I3 not closed by S09 alone. Reuse MF-A-0038/0014/0102; no additional fixture quota or implementation authorization.


## S11 / S03-I/I3 research disposition — 2026-12-09
[S11/I3-LR1](S11-I3-LR1-software-scientific-correspondence.md) ACCEPTED_WITHIN_SCOPE; three R5 core sources (CPG/OpenMath CDs/OMDoc, targeted versions), LS2/4/5/8/9, one software specimen and one 2x2 scientific model with adverse perturbations, 16/16 named checks (8+8), exact independent elimination and residual, S09 typed mock evidence reused for I3 without new calls/fixtures. I1/I2/I3 annex bounded research dispositions complete. Three new PENDING candidates MF-A-0105..0107 (107 total), prior 104 and 452 historical groups preserved. Stage1 targeted contract/source read, no caller census or actual implementation/consumer validation; independent qualification and scientific authority pending. No Supervisor code, S00, official OI or engineering admission. S10 next on owner continuation.
