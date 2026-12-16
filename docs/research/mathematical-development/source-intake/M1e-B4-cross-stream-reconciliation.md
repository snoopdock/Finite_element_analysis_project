# MDP-M1e-B4 — Proof certificates, solver correspondence and epistemically neutral failure

Date: 2026-12-17. Bounded mathematical research reconciliation, not independent proof qualification or engineering admission.
Baseline main `94f3d21e219a3fb873336be6a6158ece257885e7` (read-only engineering branch `7afb9f618333c403543e24fa8daff322065a2870`); B1–B3 preserved.

## 1. Inventory, method and scope

The frozen 660 provisional groups (G129/L129/S397/X5), 169 canonical atomic groups and 452 historical grouped routes remain unchanged; 577 queued/83 deferred, all candidate qualification PENDING. B4 selects 34 IDs disjoint from all 108 B1–B3 IDs (G8/L9/S15/X2; 29 queued/5 deferred). Cumulative 142 of 660, remaining 518. Relationships: 8 specializations, 2 equivalences restricted to a component, 19 related, 5 deferred. These are comparison hypotheses, not canonical merges or proof dependencies. All selected original statements, limitations and references preserved verbatim in the companion machine record. 47 distinct related atomic entries were inspected in the exact frozen canonical register. The eight packet labels are not a disjoint ontology.

Method: exact candidate IDs, blob bindings, original scope and checked target bodies; compare proof obligations by mathematical carrier/model class, exact step relation, and directional transfer conditions; read frozen ADR/wiki sources, create analytic sketches and finite discriminators. No new literature in this internal slice, no re-execution of historical experiments or production code.

## 2. CNF logical certificate distinctions

Fix a finite declared Boolean-variable universe V; clause a disjunction, CNF a conjunction; empty clause false, empty CNF true. Keep clause-set semantics distinct from active clause-occurrence multiset and the declared pivot order. Noncanonical duplicate literals and tautologies need explicit parser semantics; the finite test below normalizes literal sets and does not qualify the repository parser.

### RUP: model-set preservation

For active F and clause C, unit propagation on F together with unit negations of all literals in C is a sound refutation test: each propagation inference is forced by a clause whose other literals are false, hence all satisfying assignments of the starting conjunction agree with it; a detected empty residual clause or conflicting forced literals rules out every assignment. If it detects contradiction, F entails C, equivalently Mod(F)=Mod(F∧C). Unit propagation need not find every contradiction. An addition-only sequence of RUP steps ending in the empty clause therefore certifies initial UNSAT, conditional on exact input, valid steps and final operation.

The simple unsatisfiable CNF (p∨q)∧(p∨¬q)∧(¬p∨q)∧(¬p∨¬q) has no initial propagation step; adding (p) by RUP then adding the empty clause works. An invalid direct empty-clause certificate does not make that CNF satisfiable. Distinguish invalid certificate from disproven conjecture.

### RAT: satisfiability preservation rather than entailment

Use the explicitly sufficient profile in X-M1EA-02: C nonempty, pivot p in C; for every active D containing ¬p, the ordinary resolvent (C∖{p})∪(D∖{¬p}) is tautological or implied by F (e.g. accepted RUP). Suppose M satisfies F. If it satisfies C, retain M. Otherwise every literal of C is false, including p. Flip the pivot variable to make p true. Any F clause that could become false contains ¬p; if its other literals were all false in the original M, the resolvent would be false in M, contradicting implication. Thus every such clause has another true literal (including the case of a tautological resolvent, whose falsity is impossible); those literals are unchanged or became true by the flip. With clause semantics and normalized literal sets as stipulated, the repaired M satisfies F∧C. Conversely every F∧C model satisfies F. Thus F and F∧C are equisatisfiable, but not necessarily equivalent model sets. Example F empty, C=(p), pivot p: no opposing clause, so RAT vacuously passes yet models with p=false are excluded.

This is a soundness sketch for the stated sufficient condition; not a claim that all full-DRAT variants share the same exact resolvent test, pivot/parser behavior, proof format or completeness. ADR-073/E-0655 specifies first literal pivot and RUP checks on every non-tautological ordinary resolvent in controlled structured format. Need independent exact correspondence to code, active multiplicities, pivot polarity, normalization and parser. No native DRAT text, LRAT hints, SMT theory lemmas or out-of-range literals silently admitted.

### Mixed proof-state edits

Removing one active clause occurrence weakens a formula: Mod(F)⊆Mod(F′). For an accepted RUP or RAT addition, satisfiability of F implies satisfiability of F′; for a deletion the same implication holds. Compose forward across all steps; if final state contains the empty clause, it is unsatisfiable, so initial state is unsatisfiable by contrapositive. This does **not** make every intermediate clause entailed by the original CNF. A missing deletion target is a checker rejection under ADR-074/E-0656, not scientific falsity. Deletion matches order-insensitively while addition pivot ordering matters; duplicate occurrences require correct one-at-a-time change. Proof-state deletion does not change canonical semantic-state truth, findings or source content.

## 3. Solver correspondence, proof identity and epistemic scope

Separate four objects: source obligation O under its admissible interpretation, normalized solver formula F, certificate C plus checker K, and validation/admission receipt. Define S as source countermodel set for O, T as encoded satisfying assignments. To transfer an encoded UNSAT verdict to no source countermodel, it suffices to show each source countermodel maps to some satisfying assignment of F (S→T, preserving relevant predicate/bindings). A source countermodel is obtained from a verified encoded SAT assignment only when decoding yields an admissible source countermodel (T→S for all candidate assignments used, or independently check the particular decoded one). Equisatisfiability alone decides existence but does not transport arbitrary individual witnesses or proofs. For positive entailment encoding F=Γ∧¬Q under aligned semantics, a verified UNSAT certificate discharges exactly that scope. Extra constraints may erase source countermodels; weaker encoding may introduce spurious ones. Proof validity is not fidelity. For checked Π⊨q and advertised Γ, Γ⊨Π suffices for Γ⊨q by model inclusion; syntactic header equality is stronger, and derivability of q independently from Γ need not validate a mismatched receipt. Auxiliary assumptions must be explicit; refuting h∧j does not refute h alone.

For a proof transformation, each step must satisfy mapped rule, premises, substitutions, side conditions, discharge and occurrence/history policies, or be replaced by a justified macro or admissible no-op. Equal endpoints or same truth value cannot establish a particular proof trace. A selected DAG with all conjunctive premises and grounded roots suffices for one derivation (strict rank on chosen body-to-head dependencies suffices in finite positive rules). One path through a grouped inference is not sufficient. Selected proof need not include competing supports or all cuts; do not promote selected proof slicing to lineage completeness. A countermodel of argument requires all premises true and conclusion false in an admitted model, not an arbitrary failure of an inference search. Keep material conditional, semantic consequence, derivability, actually performed proof and policy admission distinct. PE05-D1 correction and historical directional Alpha-route qualification remain scoped, not general native completeness or author-confirmed erratum. No FOL reconstruction without trigger.

A SAT certificate must bind every declared variable and satisfy each clause (ADR-068); a small bounded exhaustive assignment check is a different verification route. ADR-065's historical at-most-12-variable reference bound does not generalize to theory/optimization/arbitrary scale. An external process must echo bound protocol, input, request and registered solver identity; proof checker identity/version, scope, certificate format and digest are additional independent obligations. A digest verifies content only relative to trusted expected binding, not truth/authority or actual invocation. The frozen G3.4.2 design documents explicitly distinguish controlled process execution from OS-level network/filesystem isolation. No current environment/backend diagnosis.

## 4. Graph and finite negative certificates

**Exact radius:** in complete admitted finite unit-hop graph, for d(s)=0 and all other admitted labels positive integers ≤k, require a parent edge from depth d(v)-1 for each reached v≠s. Parent descent gives actual root path of length d(v). For every eligible outgoing edge u→v from reached u with d(u)<k, require v reached and d(v)≤d(u)+1. Induction along any shortest path of length ≤k gives inclusion and upper bound on d; parent path gives lower bound. Combining yields exact radius and shortest labels. For k=0 only root; unbounded finite reachability uses closure of every reached vertex. Need actual eligible-incidence enumeration, not only reported edges. Parent witness existence is not observed traversal; exact result A, permitted ordered prefix B and trusted actual execution C are separately typed. Certificate transport may be refused if old parent disappears despite an equal alternate path; refusal does not establish inequality. Checker complexity under bounded primitive lookup is not engine wall clock, I/O, sorting or observer instrumentation cost.

**Inductive cover:** for fixed transition relation and admitted I, I⊆X and post(X)⊆X imply Reach(I)⊆X by induction on trace length, even when traversal does not terminate. If X excludes goal G, no reachable goal exists. If additionally every x∈X has a valid initial-to-x trace, X=Reach(I). Closed cover alone can contain unreachable states; partial trace alone may omit reachable states. Symbolic certificate needs independently checked initial inclusion, universal consecution and goal exclusion over exact declared profile; a budgeted CEGAR stop or nonempty arc-consistent domains are not certificates. Three Boolean variables with pairwise disequality on a triangle are locally supported yet globally unsatisfiable. Initial inconsistency is distinct from verified unreachable; scope/grounding completeness matters. A bounded positive witness can suffice even when global exploration is incomplete, if independently checked and actually admitted.

**Finite-sample negative synthesis:** for sample E⊆D, shared grammar H, if ∀h∈H ∃x∈E ¬Φ(h,x), then no h succeeds on all D. For finite H, if each h has a counterexample, pick one witness for each; for infinite H finite sample need not exist (integer constants c>x for every integer x). Independent per-example grammar choice changes quantifier order: two candidates succeeding on different points provide ∀x∃h but not ∃h∀x. Any reduction must faithfully couple evaluation, not reason from solver search failure. Historical restricted LIA results and complexity claims remain deferred; no new performance or general decidability statement.

## 5. Neutral failure and resource boundaries

Separate semantic truth, verification outcome and operational reason:
| Evidence or event | Licensed scoped result |
|---|---|
| Independently checked assignment satisfying exact CNF | verified SAT |
| Independently checked terminal UNSAT certificate, or exact exhaustive absence under complete bounded scope | verified UNSAT |
| External SAT/UNSAT assertion alone | candidate observation; no validated truth |
| Incorrect step, wrong input, malformed or unsupported receipt | receipt rejected; no opposite verdict |
| Missing artifact, digest/size mismatch, parse/resource exhaustion, timeout | unaccepted under envelope; no opposite verdict |
| Independently verified model contradicting external UNSAT | validated SAT counterevidence; external claim refuted within exact input scope |
| Checked proof but fidelity/authority not established | encoded judgment only; source admission HOLD |

Historical ADR-070/072/075/078 maintains this semantic neutrality (large unsupported UNSAT remains observed/partial); retain operational reason rather than conflate unavailable, invalid and independently refuted. Independent fallback may establish a verdict under its own envelope, not rehabilitate an invalid certificate. Do not equate any finite step count, byte cap or frame bound with total execution time, parsing, memory, grounding or active clause DB. Streaming JSONL avoids accumulating entire proof-step list; active F still grows and must be bounded. Detached reference uses trusted store selector, exact size/hash, CNF digest, proof format; not arbitrary retrieval/command authority. Source describes verified open handle and rewind; does not by itself establish file immutability during parsing or crash/concurrency safety. Reopen E-0752 on actual qualification trigger. No current bug claim. Proof checking does not prove process containment.

## 6. Selected candidate relationships

| Candidate | Primary topic | Scoped relationship | Reconciliation | Remaining obligation |
|---|---|---|---|---|
| MDP-G-B01-05 | RESOURCE | RELATED_TO → MF-A-0025 | Checker operation count is not actual native execution or total runtime. | Specify cost model, sorting, payload and I/O; check actual observation separately. |
| MDP-G-B01-13 | GRAPH_CERT | SPECIALIZES_UNDER → MF-A-0042 | Parent paths witness no extras; complete eligible-incidence inequality supplies no omissions within radius. | Prove label and radius convention, independently bind incidence inventory. |
| MDP-G-B01-15 | RECEIPT | RELATED_TO → MF-A-0135 | Mathematical result, ordered allowed events and trusted observed execution are distinct. | Qualify independent event relation and observer, not hash or counters. |
| MDP-G-B04-05 | CORRESPONDENCE | SPECIALIZES_UNDER → MF-A-0060 | Backend commutation is operation-equivalence under admitted encode/decode and every protected observation. | Check total admitted domain, refusal and observation contracts. |
| MDP-G-B04-22 | CORRESPONDENCE | DEFERRED_RELATED → MF-A-0062 | Compatibility, native invocation, certificate and policy are distinct historical profiles. | Reopen selected native profile only on gate; do not activate. |
| MDP-G-B06-03 | GRAPH_CERT | EQUIVALENT_UNDER_COMPONENT → MDP-G-B01-13 | Same root/parent/closure unit-hop certificate at fixed graph and radius, not checker work or receipt. | Preserve cost and inventory obligations, do not collapse records. |
| MDP-G-B06-04 | GRAPH_CERT | SPECIALIZES_UNDER → MF-A-0042 | Transported certificate establishes same exact result if independently accepted, converse fails with alternate parent. | Verify successor graph and old parent eligibility; no automatic receipt reuse. |
| MDP-G-B06-13 | RESOURCE | RELATED_TO → MF-A-0160 | Per-frame cap does not bound aggregate bytes/time/memory, just as vertex count does not bound occurrences. | Measure and enforce aggregate and active-state limits independently. |
| MDP-L-B01-21 | NEUTRAL_FAILURE | RELATED_TO → MF-A-0025 | Finite CEGAR stops need proof of closure or concrete witness rather than budget status. | Require sound abstraction, concrete recheck, progress and scoped completeness. |
| MDP-L-B02-04 | NEGATIVE_CERT | SPECIALIZES_UNDER → MF-A-0028 | Local absence licenses negation only in exactly covered authoritative predicate extension. | Check version, universe, predicate and enrichment. |
| MDP-L-B04-10 | NEGATIVE_CERT | RELATED_TO → MF-A-0036 | Finite sample exclusion is quantified over shared hypothesis and witnesses; finite sample may not exist for infinite H. | Preserve grammar scope, independently establish universal candidate exclusion. |
| MDP-L-B04-11 | CORRESPONDENCE | DEFERRED_RELATED → MF-A-0013 | One shared expression over all samples differs from independent expression choices. | Review exact encoding theorem and solver capability; no realization claim. |
| MDP-L-B04-16 | PROOF_STRUCTURE | SPECIALIZES_UNDER → MF-A-0008 | Conjunctive rule applications are grouped, alternatives distinct; selected proof requires grounded roots. | Validate all premises, binding, side conditions and rank. |
| MDP-L-B04-26 | RECEIPT | RELATED_TO → MF-A-0135 | Check exact encoded formula, theory and assumptions; mapping to source proposition separate. | Bind checker, input and proof identities plus representation fidelity. |
| MDP-L-B04-28 | PROOF_STRUCTURE | RELATED_TO → MF-A-0041 | One selected grounded proof slice is sufficient for its conclusion, not complete lineage. | Retain all premises and roots of selected applications; do not infer exhaustive cuts. |
| MDP-L-B05-05 | CORRESPONDENCE | RELATED_TO → MF-A-0032 | Formal proof transfers only with justified interpretation and premise discharge; authority remains separate. | Require source-to-encoding mapping and transfer implication. |
| MDP-L-B05-21 | RESOURCE | RELATED_TO → MF-A-0025 | Finite campaign count is not enforced wall-clock, memory or actual calls. | Bound eager reads, retries, checks and native effects. |
| MDP-S-B04-10 | CORRESPONDENCE | RELATED_TO → MF-A-0032 | A refutation of conjunction excludes only that conjunction, unless auxiliary hypotheses secured. | Bind whole background and verify the actual countermodel. |
| MDP-S-B07-04 | GRAPH_CERT | SPECIALIZES_UNDER → MF-A-0094 | Inductive cover establishes upper inclusion; concrete traces establish lower inclusion; goal-free cover sufficient for negative decision. | Check all successors, initial profile and goal; exact count needs both. |
| MDP-S-B08-11 | NEUTRAL_FAILURE | RELATED_TO → MF-A-0117 | Local support filtering is not global satisfiability; exhaustive branching can certify nonexistence. | Include empty domains, complete assignment coverage, resource status. |
| MDP-S-B10-04 | PROOF_STRUCTURE | RELATED_TO → MF-A-0127 | Semantic entailment and reversible normalization differ; directed rule needed false-to-true. | Qualify historical source correction and rule sequence, not full completeness. |
| MDP-S-B10-06 | CORRESPONDENCE | DEFERRED_RELATED → MF-A-0047 | Valuation substitution preserves truth while changing occurrences and step identity. | Prove step lift or checked macro/zero-step; no raw syntactic group action. |
| MDP-S-B12-14 | NEUTRAL_FAILURE | RELATED_TO → MF-A-0141 | Verified reachability, verified exclusion, rejected receipts, initial inconsistency and budget failure are separate. | Pin input and enforce all unmetered work separately. |
| MDP-S-B12-15 | NEGATIVE_CERT | DEFERRED_RELATED → MF-A-0141 | Symbolic invariant requires initiation, consecution and exclusion; complexity profile not automatically transferred. | Reopen source complexity and certificate language before generalization. |
| MDP-S-B13-16 | RECEIPT | DEFERRED_RELATED → MF-A-0135 | Unfolded endpoint equality loses sharing kernel; resource refusal not false. | Qualify compact checker, exact frame, fresh IDs and actual execution. |
| MDP-S-B20-04 | NEUTRAL_FAILURE | RELATED_TO → MF-A-0038 | Neural candidate ranking differs from deterministic checking and authority. | No automatic hard permission; preserve fallback and HOLD. |
| MDP-S-B21-01 | CORRESPONDENCE | RELATED_TO → MF-A-0031 | Material truth, consequence, derivability, actual proof and admission require distinct typed relations. | Do not generalize historical inclusion order to FOL; retain trigger. |
| MDP-S-B21-08 | RECEIPT | RELATED_TO → MF-A-0034 | Truth preservation at one model/endpoint not proof-rule qualification. | Verify each exact step, rules and side conditions; retain PE05-D1 correction. |
| MDP-S-B23-04 | RECEIPT | RELATED_TO → MF-A-0135 | Valid argument form does not establish performed trace or factual premises. | Check dependencies, discharge, frame and rule equivariance. |
| MDP-S-B23-17 | NEGATIVE_CERT | SPECIALIZES_UNDER → MF-A-0036 | Counterargument witness requires all advertised premises and false conclusion under admitted model. | Check background transport and whole argument identity. |
| MDP-S-B24-03 | GRAPH_CERT | EQUIVALENT_UNDER_COMPONENT → MF-A-0042 | Exact reachable set via closure and genuine root path is exact finite saturation for unary arc rules. | Separate finite monotone traversal from external extraction and solver runtime. |
| MDP-S-B26-03 | PROOF_STRUCTURE | RELATED_TO → MF-A-0032 | Conditional compilation from selected proof requires all residual hypotheses, not all alternative proofs. | Pin frontier, version, scope and distinguish signed OUT from premise. |
| MDP-X-M1EA-01 | CNF_PROOF | SPECIALIZES_UNDER → MF-A-0001 | RUP is a sufficient entailment test; addition preserves model set. | Prove propagation soundness, exact CNF, proof order, strict terminal empty. |
| MDP-X-M1EA-02 | CNF_PROOF | RELATED_TO → MF-A-0034 | RAT pivot-resolvent condition preserves satisfiability rather than truth at every model. | Verify exact pivot, active multiset, tautologies, deletion and parser correspondence. |

## 7. Frozen-source targeted reading and coverage

All 17 exact historical source blobs verified at their frozen stage ref. Read entire short ADR/wiki records at intake depth; 3 already read, 14 new (12 metadata-only, 2 historical deferred); 191→205 distinct source IDs with reading overlay, residual metadata-only 326→314, 807 without reading overlay. Original 1012 source rows/dispositions unchanged. This overlay is not full reading of all literature or verification of source-reported implementation.

- M1A-E-0645 — `docs/decisions/ADR-063-no-implicit-formal-solver-activation.md`, blob `c8d42e6373f5f96cc7ce4cc95794ee16f1be9d93`, ref `9bd319c3a9942327378735d5f1177d678539ba70`, lines 1–12; METADATA_SCREENED_DEFERRED_WITH_TRIGGER → READ_FOR_B4_INTAKE.
- M1A-E-0647 — `docs/decisions/ADR-065-bounded-reference-solver-before-external-solver-activation.md`, blob `65bf2b774d2aa408e19933b75ae3364e9c5a668e`, ref `9bd319c3a9942327378735d5f1177d678539ba70`, lines 1–13; METADATA_SCREENED_DEFERRED_WITH_TRIGGER → READ_FOR_B4_INTAKE.
- M1A-E-0650 — `docs/decisions/ADR-068-independent-certificate-validation-before-evidence-promotion.md`, blob `8d8c5aa16a80bd7a213883a7c58f2bfcfe880d8e`, ref `9bd319c3a9942327378735d5f1177d678539ba70`, lines 1–22; DEFERRED_HISTORICAL_EVIDENCE → READ_FOR_B4_INTAKE.
- M1A-E-0651 — `docs/decisions/ADR-069-external-solver-protocol-binding-and-inactive-by-default-registration.md`, blob `7e0c447467f71fb52ac1d30db0afeb10a1b55fda`, ref `9bd319c3a9942327378735d5f1177d678539ba70`, lines 1–21; METADATA_SCREENED_DEFERRED_WITH_TRIGGER → READ_FOR_B4_INTAKE.
- M1A-E-0652 — `docs/decisions/ADR-070-proof-carrying-unsat-requires-repository-owned-checker.md`, blob `b0aefdd49db4bac2d5e99fa62beea78ae665f1fc`, ref `9bd319c3a9942327378735d5f1177d678539ba70`, lines 1–24; METADATA_SCREENED_DEFERRED_WITH_TRIGGER → READ_FOR_B4_INTAKE.
- M1A-E-0653 — `docs/decisions/ADR-071-addition-only-rup-as-reference-unsat-proof-format.md`, blob `b3301ef009a59622dfa0118d220a060f0688e91b`, ref `9bd319c3a9942327378735d5f1177d678539ba70`, lines 1–26; READ_FOR_INTAKE → READ_FOR_B4_INTAKE.
- M1A-E-0654 — `docs/decisions/ADR-072-proof-checker-resource-limits-are-epistemically-neutral.md`, blob `d7182f1564cef3fc20655536d300710434150345`, ref `9bd319c3a9942327378735d5f1177d678539ba70`, lines 1–21; READ_FOR_INTAKE → READ_FOR_B4_INTAKE.
- M1A-E-0655 — `docs/decisions/ADR-073-repository-owned-drat-proof-checking.md`, blob `05e44284c697707ec131cfe0bb82d5e43388e5db`, ref `9bd319c3a9942327378735d5f1177d678539ba70`, lines 1–15; READ_FOR_INTAKE → READ_FOR_B4_INTAKE.
- M1A-E-0656 — `docs/decisions/ADR-074-drat-deletion-is-proof-state-not-semantic-state.md`, blob `8cef78b01b48b3aa440fa05946eef62f8a16f496`, ref `9bd319c3a9942327378735d5f1177d678539ba70`, lines 1–12; METADATA_SCREENED_DEFERRED_WITH_TRIGGER → READ_FOR_B4_INTAKE.
- M1A-E-0657 — `docs/decisions/ADR-075-drat-resource-exhaustion-is-epistemically-neutral.md`, blob `317e48566d9eb0d4ae4e920c25b3492ef13e5891`, ref `9bd319c3a9942327378735d5f1177d678539ba70`, lines 1–9; METADATA_SCREENED_DEFERRED_WITH_TRIGGER → READ_FOR_B4_INTAKE.
- M1A-E-0658 — `docs/decisions/ADR-076-detached-proof-references-are-content-addressed-not-locations.md`, blob `a3acc93d3c20e63c117de13c81a7a2dce09eb376`, ref `9bd319c3a9942327378735d5f1177d678539ba70`, lines 1–32; METADATA_SCREENED_DEFERRED_WITH_TRIGGER → READ_FOR_B4_INTAKE.
- M1A-E-0659 — `docs/decisions/ADR-077-streaming-proof-checking-preserves-the-existing-logical-boundary.md`, blob `2cab89ac0bf22736e56c1e9be1cca5cc5b042008`, ref `9bd319c3a9942327378735d5f1177d678539ba70`, lines 1–31; METADATA_SCREENED_DEFERRED_WITH_TRIGGER → READ_FOR_B4_INTAKE.
- M1A-E-0660 — `docs/decisions/ADR-078-proof-retrieval-and-resource-failure-are-epistemically-neutral.md`, blob `57bc5764076d7d6d21e67936d7113670282901af`, ref `9bd319c3a9942327378735d5f1177d678539ba70`, lines 1–24; METADATA_SCREENED_DEFERRED_WITH_TRIGGER → READ_FOR_B4_INTAKE.
- M1A-E-0745 — `docs/wiki/G3.4.2_External_Solver_Containment_and_Certificate_Validation.md`, blob `6cc237608fc935e998145dd5658a7a97b09f8b37`, ref `9bd319c3a9942327378735d5f1177d678539ba70`, lines 1–119; DEFERRED_HISTORICAL_EVIDENCE → READ_FOR_B4_INTAKE.
- M1A-E-0748 — `docs/wiki/G3.4.3_Proof_Carrying_UNSAT_and_RUP_Checking.md`, blob `1cd86da91aa1ccd4416f414c9641c5c78563cbbf`, ref `9bd319c3a9942327378735d5f1177d678539ba70`, lines 1–75; METADATA_SCREENED_DEFERRED_WITH_TRIGGER → READ_FOR_B4_INTAKE.
- M1A-E-0750 — `docs/wiki/G3.4.4_Repository_Owned_DRAT_Proof_Checking.md`, blob `726ddc62c3915044e34aa4070173352381b92217`, ref `9bd319c3a9942327378735d5f1177d678539ba70`, lines 1–11; METADATA_SCREENED_DEFERRED_WITH_TRIGGER → READ_FOR_B4_INTAKE.
- M1A-E-0751 — `docs/wiki/G3.4.5_Detached_and_Streaming_Proof_Artifacts.md`, blob `36b01a72c4ba9ac99032b3b33e235d06c0adaa92`, ref `9bd319c3a9942327378735d5f1177d678539ba70`, lines 1–9; METADATA_SCREENED_DEFERRED_WITH_TRIGGER → READ_FOR_B4_INTAKE.

## 8. Detached mathematical discriminators

Run the companion JavaScript with Node.js. Executed directly in V8 during preparation, no repository imports. The Boolean test enumerates all 512 subsets of the nine normalized non-tautological clauses (including empty) on two variables and every candidate clause/pivot in that restricted profile. Independent truth-table check of semantic implications; not a completeness or exact repository checker test. Formula deletion fixture includes duplicate occurrence lifecycle. Exact radius fixture enumerates all 64 loop-free directed graphs on three labelled vertices, roots, radii 0..2 and distance-label arrays in {-1,0,1,2}; checks existence of eligible parent rather than a specific provided parent receipt. Cover fixture enumerates initial/cover/goal subsets, uses independent BFS reachability. Directional model coverage uses one common four-element valuation universe and set inclusion, not actual solver translation. Sequence examples exercise a toy checker only. No tautological input clauses, variable-range fuzzing, native textual format or full DRAT parser, actual artifact transport, streaming memory measurement, or historical replay. Counts are overlapping case iterations and predicates, not independent statistical observations.

| Fixture | Iterations | Assertions passed |
|---|---:|---:|
| RUP acceptance versus full truth-table model preservation | 4608 | 9216/9216 |
| RAT pivot-resolvent acceptance versus truth-table satisfiability and model repair | 6144 | 7680/7680 |
| Deletion occurrence semantics and satisfiability weakening | 2304 | 6912/6912 |
| Proof sequence, endpoint binding, scope and resource refusal | 13 | 16/16 |
| Exact radius certificate vs breadth-first distance, directed three-vertex graphs | 36864 | 36864/36864 |
| Inductive cover vs exact reachability and goal-free exclusion | 4096 | 40960/40960 |
| Directional model coverage and premise transfer on four valuations | 256 | 4608/4608 |
| Quantifier-order, local consistency, transport and aggregate limits | 5 | 10/10 |
| Total | 54290 | 106266/106266 |

Structural assertions (14):
- 660 unique provisional groups all PENDING
- 169 unique canonical groups all PENDING
- 452 historical grouped routes retained
- 108 prior selected IDs unique and disjoint
- 34 exact new selections
- 20 selected ledgers/register plus canonical match frozen blobs and main tree
- Original statements and limits retained without rewriting
- All selected original related atomic IDs resolve to inspected source bodies
- All explicit targets resolve
- 29 queued and 5 deferred unchanged
- Global 577 queued 83 deferred
- All 17 frozen ADR/wiki source blobs verified
- 14 targeted new reads, including 12 metadata-only and two historical deferred
- 1012 frozen source rows unchanged

This is bounded mathematical testing and explanatory derivation, not independent general proof qualification, implementation validation or backend admission.

## 9. Research leads, not new OI numbers

- **M1EB4-OPEN-01 — RAT profile and parser correspondence.** ADR-073 states ordinary non-tautological pivot resolvents must be RUP; this packet proves a sufficient condition and does not qualify exact checker/parser semantics, full DRAT or native formats. Trigger: Before checker admission, independently validate active multiset, pivot, normalization, variable range, exact operation sequence, deletion/terminal semantics. Sources: M1A-E-0655, M1A-E-0656, M1A-E-0750.
- **M1EB4-OPEN-02 — Proof/fidelity direction.** A certificate about the wrong encoded obligation cannot transfer; model coverage directions differ for UNSAT and SAT; graph endpoint or shape cannot substitute for exact step witness. Trigger: Before M2 admission of translated obligations, pin model/valuation mappings, check assumptions/side conditions and appropriate directions. Sources: MDP-L-B04-26, MDP-L-B05-05, MDP-S-B10-06.
- **M1EB4-OPEN-03 — Resource accounting and detached artifact lifecycle.** Streaming avoids accumulated step sequence, not active formula size; exact handle/hash identity does not by itself prove immutability during validation or crash/concurrency safety. Source records describe design; current implementation not examined. Trigger: Before detached/streaming qualification reopen recovery/concurrency E-0752 and test mutation and bounded parser/active state. Sources: M1A-E-0658, M1A-E-0659, M1A-E-0751, M1A-E-0752.
- **M1EB4-OPEN-04 — Result versus actual execution and authority.** An accepted semantic certificate neither establishes native execution nor grants permission; controlled external process design is not OS sandboxing. Trigger: Before actual adapter qualification require independent observation and explicit containment/activation policy, not capability metadata. Sources: M1A-E-0645, M1A-E-0651, M1A-E-0745, MDP-G-B01-15.
- **M1EB4-OPEN-05 — Finite grammar and symbolic negative certificates.** Finite samples can exclude all fixed hypotheses only with faithful shared-expression encoding; no universal completeness for infinite grammar or unrestricted symbolic evolution. Trigger: Before negative solver use require checked coverage, exact grammar and symbolic initiation/consecution/exclusion. Sources: MDP-L-B04-10, MDP-L-B04-11, MDP-S-B12-15.

No new OI defect assigned without current evidence; no existing OI closure. Resource/authority and native-observer gaps retained as distinct research leads.

## 10. Disposition and next boundary

B4 selected slice reconciled; M1e-B/M1 remain open. No canonical promotion, merge, solver activation, engineering or authority grant. GROOVE hold, FOL OQ11/HP09-07 deferred trigger, QF/S00 and engineering gates unchanged. Next proposed **MDP-M1e-B5 — Decision mathematics, remediation trade-offs and authority boundaries**: quantitative decision families (interval Pareto, robust weighted sums, noncompensatory constraints, uncertainty and dependence), selection versus authorization. Remaining unselected IDs and no-reading source records remain explicitly open; selection count is not proof or coverage of whole mathematics.
