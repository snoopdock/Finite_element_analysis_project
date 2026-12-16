# MDP-M1e-B7 — Typed semantic relations, context, quantification and interpretation boundaries

**Date:** 2026-12-17. **Status:** bounded selected reconciliation complete; M1e-B and M1 remain open; all dispositions PENDING. **Baseline:** `71c3ab36aeadc191b4d0d7f6076451f8a7f4e625` (main); engineering branch read-only `486d5e85d90a53940a089cbdedeaac1c1c66d1c1`. No canonical allocation, promotion, official OI changes, or current implementation conformance claim.

## 1. Scope and accounting

From the frozen 660 provisional IDs, 224 were previously selected. B7 selects 43 previously unselected IDs (G3/L6/S34; 40 queued, 3 deferred), bringing the selected overlay to **267/660** with 393 remaining. The canonical 169 and grouped historical 452 are unchanged; global 577 queued/83 deferred. The selection concentrates on typed roles, semantic view adequacy, quantifiers, binding/context, and assertion/interpretation boundaries rather than consuming every adjacent semantic candidate. The original items (including source locators, statements, limitations and triggers) are preserved verbatim in the companion machine packet; the overlay is a proposed relation, not deletion or canonical duplication. 22 frozen ledger/register blobs match the untruncated baseline tree. 66 related and selected canonical anchor bodies resolve; detailed principal mappings below are not exhaustive independent proof reviews of all 66.

| Cluster | New IDs | Principal discriminator |
|---|---:|---|
| Typed relations | 9 | tuple roles, arity, nullary and joint vs projected evidence |
| Binding and context | 12 | scope, capture, shared substitutions, interface and environment |
| Quantification | 5 | common vs separate witness, vacuity, polarity |
| Interpretation | 10 | definedness, model families, semantic vs graph evaluation |
| Assertion/evidence | 7 | content, act, commitment, source correspondence and authority |

## 2. Mathematical reconciliation

### 2.1 Typed relations and projection fidelity
For ordered typed domains A_i, R ⊆ ∏A_i. The carrier may be a binary graph with a dedicated occurrence node and indexed edges: this is not the same as projecting R into binary marginals. With three Boolean roles, even and odd parity each have four disjoint tuples but the same full pairwise projections. Their join admits all eight tuples. A decoder cannot recover either relation from just those marginals. Indexed sections R_b recover a binary relation with the complete indexing domain; a single section does not. Repeated slots, empty sections, occurrence identity and provenance require distinct obligations. A nullary occurrence has an empty argument tuple, not a missing or false value; it is outside the nonempty-slot MF-A-0015 pilot and positive-arity BG grammar unless explicitly extended. Functionality requires exactly one output per input for total operations, at most one for partial operations. Finite counts m^n, (m+1)^n, (2^m−1)^n follow by independent row choices; n=0 includes the single empty function, not zero. Historical PE17-Q5 same-arity argument-order discrepancy and Q6 ratio denominator guard retained, not newly attributed to current code. Exact role checks matter even with equal tuple counts.

### 2.2 Quantifier and polarity boundaries
Let J=∃x(P(x)∧Q(x)) and U=(∃x P(x))∧(∃y Q(y)). J⇒U; disjoint singleton extensions falsify converse. Analogously ∃m∀t Valid(m,t) implies ∀t∃m Valid(m,t), not conversely (two models each satisfying one target). An existential witness must satisfy the entire grouped obligation; independent observations are not a common witness. Boolean one-hole contexts formed by conjunction with fixed operands and negation are monotone at even and antitone at odd negation depth by composition. This does not establish substitution in arbitrary modal contexts. ∀x(A(x)⇒P(x)) is classically true for empty A; report applicable population separately, no empirical coverage or authority from vacuity. Extension families with zero models must be distinguished from families containing an empty extension. Positive type inclusion reverses under classical negation; no automatic closed-world negation.

### 2.3 Binding, schema and context
A schema has template, admissible substitutions, grammar and side conditions. Equal rendered instance sets alone cannot establish equal binding spaces (two bindings render one string versus one binding). Repeated positions are correlated. Capture-free substitution preserves the free-variable interface: on D={0,1}, P={0}, R={(0,1)}, ∃x(P(x)∧¬∃y R(x,y)) is false; accidental replacement of the inner binder with x and both arguments by x gives true. Fresh renaming changes neither truth nor scope. Closed existential truth of P and Q can agree while their pointwise maps differ; singleton conjunctive contexts distinguish the unequal maps. Finite grounding counts |D|^b over b distinct variables; b=0 admits the empty substitution, and grouped heads use the same binding. In deterministic pure evaluation, cache reuse must preserve all context-dependent inputs, not merely node ID. Sorted guards need explicit model correspondence, not just syntactic translation; binder-aware scientific codecs remain deferred.

### 2.4 Interpretation and truth status
A representation r supports exact recovery of a resolved semantic target m iff m is constant on representation fibers (MF-A-0009). An equal graph does not force equal interpretation. Material implication at a valuation, all-model consequence, calculus derivability and checked proof are separate. On a nonempty fixed model family K, all true/all false give definite status, mixed gives unresolved; any nonempty refinement preserves a definite value, while changed interpretation, inconsistent empty family or failed computation do not qualify. A partial conditional undefined outside applicability is not a Boolean conjunction false there. Zero-place truth-functional application in the historical restricted lambda profile does not bind variables or license a general truth predicate. Universal-top axiom in a strengthened SG profile changes the canonical-model assumptions: empty graph now entails ∃x top(x) in a nonempty domain although there is no query-to-empty graph node map. This is a scope counterexample to transfer, not refutation of MF-A-0114.

### 2.5 Assertion, observation and evidence
Expression types, occurrences, interpreted propositions, assertion events/roles, commitments, referents and receipts are distinct identity lanes. Selection using P and asserting Q versus selection using Q and asserting P may flatten to identical fact sets while giving unequal admissible roles. A graph projection that preserves observation types does not create verified semantic acceptance; same relation set may preserve eligibility but not submitted order or call identity. Explicit source/obligation binding and rule-specific checks remain required. Logical cut requires aligned semantics, actual grouped premises and discharged assumptions; causal, evidence and provenance paths have distinct composition licenses. Scientific content requires source, bindings, units, theory and verification separate from graph syntax. No engine implementation or Supervisor design is adopted.

## 3. Selected crosswalk

E = equivalent under *named component only*, S = specialization under stated profile, R = related (not identification), D = deferred related. Counts E6/S9/R25/D3. Original candidate's PENDING status and work route are authoritative.

| Candidate | Cluster | Proposed relation | Canonical anchor | Distinction / next obligation |
|---|---|---|---|---|
| MDP-G-B02-19 — Typed observation projection without truth promotion | assertion | RELATED_TO | MF-A-0014 | Observation allowlist does not establish semantic acceptance; Check prohibited promotion and obligation coverage. |
| MDP-G-B04-10 — Relation-list quotient preserves eligibility, not submitted order | typed | SPECIALIZES_UNDER | MF-A-0060 | Set membership is the single observation preserved; Compare ordered calls and multiplicity. |
| MDP-G-B05-01 — Per-call binding as a typed obligation | assertion | RELATED_TO | MF-A-0135 | Receipt binding is necessary, not payload correctness; Replay expected call and payload check. |
| MDP-L-B01-02 — Four semantic views and adequacy of observation | interpretation | EQUIVALENT_UNDER_COMPONENT | MF-A-0009 | Resolved recovery is precisely fiber constancy; Specify maps and authority for four views. |
| MDP-L-B01-05 — Conditional truth and applicable population | quantifier | SPECIALIZES_UNDER | MF-A-0037 | Finite applicable population makes vacuity explicit; Distinguish empty, unknown and positive denominators. |
| MDP-L-B01-14 — Definite versus indefinite semantics | interpretation | EQUIVALENT_UNDER_COMPONENT | MF-A-0012 | Same nonempty model-family status refinement; Separate empty family and unknown computation. |
| MDP-L-B01-15 — Truth indeterminacy and computational/evidential status | interpretation | RELATED_TO | MF-A-0023 | Status product adds coverage and authority coordinates; Define admissible tuples and projection losses. |
| MDP-L-B02-13 — Ontology validation and model-choice dependence | interpretation | DEFERRED_RELATED | MF-A-0050 | Model-selected shape validity differs from universal entailment; Qualify exact Horn and SHACL fragments on trigger. |
| MDP-L-B04-20 — Extension quantifiers and nonexistence | quantifier | RELATED_TO | MF-A-0093 | Union/intersection of extensions parallels may/must; Declare extension semantics and nonexistence. |
| MDP-S-B01-02 — Assertion role, content and commitment separation | assertion | EQUIVALENT_UNDER_COMPONENT | MF-A-0009 | Role recovery fails on equal content fibers; Retain event, holder and evidence identities. |
| MDP-S-B01-06 — Partial definedness versus truth-asserting conditionals | interpretation | RELATED_TO | MF-A-0055 | Conditional partial definedness differs from total Boolean truth; Specify lifted negation and applicable domain. |
| MDP-S-B02-03 — Curried relation sections and complete recovery | typed | RELATED_TO | MF-A-0015 | Indexed sections reconstruct relation but not an arbitrary record; Retain full index domain and roles. |
| MDP-S-B02-12 — Brave validation quantifier order | quantifier | RELATED_TO | MF-A-0036 | Common model witness stronger than separate witnesses; Clarify brave target grouping and empty cases. |
| MDP-S-B03-01 — Schema-instance family equality versus binding equivalence | binding | RELATED_TO | MF-A-0047 | Image equality weaker than binding transport; Test binding multiplicity and side conditions. |
| MDP-S-B03-05 — Many-sorted interpretation and guarded encoding | binding | DEFERRED_RELATED | MF-A-0047 | Sorted interpretation needs typed guards and correspondence; Qualify both model directions before any compiler. |
| MDP-S-B04-02 — Semantic independence and strict consistent refinement | interpretation | RELATED_TO | MF-A-0012 | Strict refinement requires both model witnesses; Check nonempty fixed language and countermodels. |
| MDP-S-B08-01 — Finite relation-to-function characterization and counting | typed | RELATED_TO | MF-A-0055 | Function graph requires row cardinality, not label; Verify empty input/output counting and totality. |
| MDP-S-B08-03 — Common witness strengthening and polarity-sensitive contexts | quantifier | SPECIALIZES_UNDER | MF-A-0130 | Positive/negative contexts reverse shared witness strengthening; Qualify Boolean context and binding side conditions. |
| MDP-S-B08-05 — Sort-tagged identity and nullary relation boundary | typed | RELATED_TO | MF-A-0015 | Nullary tuple outside nonempty incidence profile; Declare zero-slot record grammar, no silent coercion. |
| MDP-S-B08-06 — Selection versus assertion role nonrecoverability | assertion | EQUIVALENT_UNDER_COMPONENT | MF-A-0009 | Flattened facts collide on selection/assertion targets; Retain act and selection provenance. |
| MDP-S-B08-08 — Canonical model counterexample when universal-top semantics changes | interpretation | RELATED_TO | MF-A-0114 | Universal top changes canonical model admissibility; Keep source semantics; test changed-top separately. |
| MDP-S-B09-01 — Domain guards and empty-scope constraints in CSP reduction | typed | SPECIALIZES_UNDER | MF-A-0117 | Unary domain filtering ensures finite CSP assignment restriction; Include isolated and nullary constraints. |
| MDP-S-B09-15 — Polarity order reverses subtype inclusion | typed | RELATED_TO | MF-A-0125 | Negative predicate order reverses inclusion; Separate explicit negation and closed-world assumptions. |
| MDP-S-B11-03 — Boundary agreement versus closed truth | binding | SPECIALIZES_UNDER | MF-A-0130 | Pointwise boundary test strengthens closed truth comparison; Test distinguishing enclosing contexts. |
| MDP-S-B11-04 — Variable capture and scope order | binding | EQUIVALENT_UNDER_COMPONENT | MF-A-0048 | Naive capture invalidates scoped substitution; Check fresh renaming across nested binders. |
| MDP-S-B12-01 — Grounding scope and the empty binding | binding | SPECIALIZES_UNDER | MF-A-0039 | Finite substitutions share variables including empty binding; Check grounding with repeated slots and grouped head. |
| MDP-S-B13-04 — Pure evaluation and context-indexed memoization | binding | SPECIALIZES_UNDER | MF-A-0147 | Pure fixed environment is part of evaluation profile; Key cache on all semantic dependencies. |
| MDP-S-B13-15 — Scientific object codec and binding-context dependence | binding | DEFERRED_RELATED | MF-A-0153 | Free-variable environment and science codec beyond binder-free unfolding; Qualify typed binding, units and exact codec on trigger. |
| MDP-S-B16-04 — Scope substitution and C semantics | binding | EQUIVALENT_UNDER_COMPONENT | MF-A-0130 | Same pointwise interface replacement component; Check declared area grammar and crossing scope. |
| MDP-S-B18-01 — Expression, proposition, assertion, referent and evidence identity | assertion | RELATED_TO | MF-A-0014 | Distinct identity lanes are stronger than source witness alone; Require context and independent authority. |
| MDP-S-B18-03 — Material implication, semantic consequence and derivability | interpretation | RELATED_TO | MF-A-0034 | Consequence and derivability require different checks; Require calculus profile and checked premise receipts. |
| MDP-S-B18-05 — Formal/relative implication, symbol variation and binding | binding | SPECIALIZES_UNDER | MF-A-0018 | Global symbol transport under aligned signatures only; Retain OQ11 FOL hold and check fixed backgrounds. |
| MDP-S-B18-08 — Schema instance admission and truth predicate boundary | binding | SPECIALIZES_UNDER | MF-A-0047 | Schema membership depends on shared binding and grammar; Keep truth predicate outside syntactic admission. |
| MDP-S-B20-02 — External assertion versus internal representation and causal use | assertion | RELATED_TO | MF-A-0104 | Emitted content and causal use have different evidence; Require intervention assumptions for internal-use claim. |
| MDP-S-B20-10 — Truth labeling, naming and semantic evaluation | assertion | RELATED_TO | MF-A-0010 | Truth label requires scoped valuation correspondence; Distinguish naming, assertion and evidence. |
| MDP-S-B21-04 — Context composition, grouped premises and heterogeneous paths | interpretation | RELATED_TO | MF-A-0033 | Cut requires aligned common context and grouped premises; Verify premise grouping and relation composition license. |
| MDP-S-B21-05 — Schema identity, admissible binding and typed occurrence preservation | binding | RELATED_TO | MF-A-0047 | Typed uniform slots and admissible binding distinguish instance sets; Test correlated transforms and occurrence identity. |
| MDP-S-B21-09 — Transparent zero-place truth operator and explicit valuation | interpretation | RELATED_TO | MF-A-0010 | Transparent zero-place operator holds only stipulated valuation; No unrestricted truth predicate or self-reference. |
| MDP-S-B23-01 — Form, interpretation and relational views | typed | RELATED_TO | MF-A-0015 | Role preservation is not intensional identity; Check full arity, repeated occurrences and interpretation. |
| MDP-S-B23-02 — Admissible alternatives, scope and abstraction | binding | RELATED_TO | MF-A-0048 | Choice constraints and capture-safe abstraction require role typing; Check jointly admissible alternatives and modalities. |
| MDP-S-B23-14 — Polyadic roles, definedness and joint relation evidence | typed | RELATED_TO | MF-A-0083 | Pairwise marginals lose joint tuple evidence; Verify role-order and denominator guards separately. |
| MDP-S-B23-19 — Quantifier duality and witness-preserving transformation | quantifier | RELATED_TO | MF-A-0049 | Closed truth equivalence does not transport individual witness; Check pointwise duality and subject membership. |
| MDP-S-B26-20 — Contextual schemas, occurrence and role | typed | RELATED_TO | MF-A-0015 | Prototype schema not exact occurrence representation; Retain role multiplicity and default/verified distinction. |

## 4. Frozen-source correspondence

The source overlay uses exact frozen refs, not latest mutable docs. Fifteen targeted excerpts, including five newly reopened metadata-only rows, bring cumulative distinct reading overlay to 225/1012; 296 metadata-only residuals, 787 with no reading overlay. Original 1012 source rows and routes unchanged. These are historical source reports/ADRs, not fresh inspections of current executables. S01 meaning and S02 representation separate correspondence; S04 ontology and S07 identity separate model/constraint and view equivalence; SG02 documents positive arities and explicit roles; PE02, PE03, PE05, PE13 and PE17 preserve scope, assertion, binding and role distinctions. ADR-027/028/030/039 articulate identity, projection, vocabulary and context; M7.5.16 historical qualification distinguishes narrow supported, insufficient, contested and unknown.

| Source ID | Immutable blob | Targeted lines | Path |
|---|---|---|---|
| M1A-M-0044 | `dd72c971a800ae9f9ccbe1084442ee676db5329c` | 37–59 | docs/research/semantic-engine/S01-LR1-foundations-of-meaning.md |
| M1A-M-0046 | `3ba33387524fc1a23ed4644e32122dc4642484e2` | 38–56 | docs/research/semantic-engine/S02-LR1-graph-representations-of-meaning.md |
| M1A-M-0052 | `651bf9bf8f063315474be34ee3fa14cc314c0e4b` | 38–53 | docs/research/semantic-engine/S04-LR1-ontology-constraints-and-schemata.md |
| M1A-M-0059 | `7a5daff880fbcf7c6e50bb7497dab3e341dba0ad` | 38–43 | docs/research/semantic-engine/S07-LR1-identity-equivalence-and-context.md |
| M1A-M-0078 | `b5de1d8d4cd91ebe8689c4f2bd137b6c8b5900ec` | 17–39 | docs/research/semantic-engine/SG02-LR1-conceptual-graphs.md |
| M1A-M-0098 | `5096d00bb1d28e2226328e83392389861ede5257` | 66–96 | docs/research/semantic-engine/primary-examination/PE-02-U03-sentence-proposition-judgment-statement-fact.md |
| M1A-M-0099 | `6e549bcd78beac7ef30fc7fa66a4b8fb6aeef480` | 5–32 | docs/research/semantic-engine/primary-examination/PE-03-U05-schema.md |
| M1A-M-0101 | `e89a7e139c09a0ebc1e31f6e374d9f8313fdeaee` | 11–41 | docs/research/semantic-engine/primary-examination/PE-05-U06-tarski-t-schema-tautology.md |
| M1A-M-0109 | `278511a473ce028931772925e7e97dc3dde6d295` | 32–49 | docs/research/semantic-engine/primary-examination/PE-13-U04-meanings-of-form.md |
| M1A-M-0113 | `a88ee666722c884a81bfa45eaf68504ba8ae811a` | 27–44 | docs/research/semantic-engine/primary-examination/PE-17-U08-conditions-and-consequences.md |
| M1A-E-0599 | `066efa359078ae004b1a89daf4a27ba6fd96f5f2` | 18–29 | docs/decisions/ADR-027-Semantic-Identity-and-Representation-Boundary.md |
| M1A-E-0600 | `ee69e3cd3f32884460b4447093fca0954a005f6b` | 15–35 | docs/decisions/ADR-028-Semantic-Projection-Boundary.md |
| M1A-E-0602 | `4c193d19a49526213154bf25360372548d5e2a9c` | 12–24 | docs/decisions/ADR-030-Semantic-Vocabulary-Governance.md |
| M1A-E-0615 | `4f186f76003d466a5425d57f32a04c6eeee3b694` | 3–18 | docs/decisions/ADR-039-semantic-context-versioning.md |
| M1A-E-0227 | `1552b9c205ae480ffc32d382132af26c83569421` | 21–44 | docs/audit-engine/AE-32C-M7.5.16-Semantic-Evidence-Qualification-and-Rule-Specific-Adjudication.md |

## 5. Executed finite investigation

Run `node M1e-B7-finite-discriminators.js`. Executed detached JS in V8 with finite enumerations and explicit set/bit oracles; 14529 case iterations, **41634 assertions passed**. Iterations/conditions are correlated, not statistical observations. Tests cover representative components and counterexamples, not every candidate or source theorem.

| Family | Iterations | Assertions passed |
|---|---:|---:|
| Indexed sections, function graph cardinalities, empty domains | 689 | 6932 |
| Joint ternary evidence versus pairwise projections and role permutations | 320 | 2433 |
| Quantifier order, common witnesses, polarity and vacuity | 1026 | 8653 |
| Nested variable binding, boundary equivalence and capture | 4504 | 12834 |
| Nonempty model-family refinement and separate empty status | 7966 | 10570 |
| Guarded typed scope, empty binding and partial truth | 24 | 212 |

14 structural assertions passed:
- 660 unique provisional groups all PENDING
- 169 unique canonical groups all PENDING
- 452 grouped historical routes retained
- 224 prior IDs unique
- 43 new disjoint IDs
- 22 ledger/register blobs match untruncated main tree
- Original statements, limits, statuses and routing preserved
- All 66 referenced canonical bodies resolve as PENDING
- All selected relations and next obligations resolve
- 40 queued and 3 deferred with original triggers
- Global 577 queued and 83 deferred
- 15 exact frozen source blobs verified
- All 5 new reading overlays are residual metadata
- 1012 unique original source rows retained

## 6. Open investigation leads and unchanged gates

- **B7-LEAD-01:** Historical PE17-Q5 manuscript argument role mismatch; PE17-Q6 definedness caveat. Retain original source and corrected candidate; collate published editions only on selected trigger; not a new current repository defect.
- **B7-LEAD-02:** Zero-place relation and universal-top interpretation differ from positive-arity BG/SG profile. Explicit grammar and model class correspondence before extending any codec; no source-theorem refutation.
- **B7-LEAD-03:** Scope-sensitive cache, schema binding, claim/evidence role and typed-nullary admission. Reproduce current producer/consumer behavior under S00/QF gate before official OI change.
- **B7-LEAD-04:** Sorted guard translation, Horn/SHACL model choice, and scientific binder-aware codec. Keep all three original deferred triggers; no promotion.

- No frozen candidate/source rewrites, canonical promotion or semantic merge.
- No engineering, solver/backend activation or new literature in this internal reconciliation.
- GROOVE hold and FOL OQ11/HP09-07 deferred trigger remain.
- QF/S00 and engineering gates unchanged.
- Research leads, no new current OI defect assertion or closure.

No new literature acquisition, native backend, production test, solver, historical run replay or canonical proof qualification. Finite countermodels establish failure of named unrestricted transfer claims when they instantiate the assumptions; passing finite enumeration does not establish general completeness. The three deferred profiles remain deferred, with original triggers. No current OI newly assigned or closed.

## 7. Handoff

Proposed **MDP-M1e-B8 — Information recovery, abduction, discovery and evidential identification boundaries**, covering exact recovery and expressibility, distinction from inference/abduction, candidate discovery and independent evaluation, coverage denominator, neural proposal vs verified semantic evidence. Scope remains a disjoint selected slice of 393 remaining IDs, not automatic promotion.
