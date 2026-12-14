# G04.1 — Research evidence, capability boundaries and admission semantics

2026-12-15 | Prospective research only | Main supplemental research | MDP-HOLD-001 unchanged.

## 1. Baseline and intent

G03.5 at 1286d7a774e597353e412607ab8a23495b6c9244 completed scoped historical-modern qualification, not universal GROOVE verification. Its [manifest](g035-consolidated-capability-boundary.json) is pinned at Git blob f42a63c39a23ef10712a4652cf2395bce9770c7e. All 18 report/result and input pins were reread at this commit and matched connector-reported blob IDs. This is remote readback, not a local byte hash. The two observed subsequent main commits at ba1e0a3774b27377fcc87292d16a6e6c775c032a affected Graphify snapshots only. No new native execution, production edit or stage1 edit is required.

## 2. Finite programme

G04.1 evidence and admission semantics; G04.2 graph representation/identity/correspondence; G04.3 match/transformation/morphism/rewrite; G04.4 closure/properties/completeness; G04.5 temporal/fairness/counterexamples; G04.6 backend selection/rejection/verification; G04.7 consolidated contract, corruption tests and integration-readiness review. These are prospective research subdivisions, not deployment authority.

## 3. Formal boundary

Define a research record R=(anchor, profile, scope, capability, recorded disposition, obligation). The anchor denotes an immutable source commit and exact manifest blob, not a signature or proof of native correctness. Profile is historical or modern. Scope is the entire original profile record, compared as a JSON value, not guessed from a version string. The capability vocabulary consists of exactly the 16 G03.5 categories. Disposition and obligation remain verbatim; mixed evidence statuses are not flattened into a boolean. The profile records are asymmetric; modern runtime/effective configuration details must later be resolved through pinned reports, not invented as fields in this source manifest.

For a request q, the research lookup returns RESEARCH_RECORD_ONLY iff the trusted contract has the declared authority boundary, q has exactly the declared keys, purpose is RESEARCH_INVENTORY_CITATION, anchor and profile scope match, the capability is known and the requested disposition is verbatim. Otherwise REJECTED. Both outcomes have authorizes_new_execution=false, production=false, mdp_hold=UNCHANGED. Even NOT_AUTHORIZED can be cited as a negative research record; it cannot be converted to permission. No native-result certification is exposed. Source authenticity and trusted code loading are preconditions; the in-memory lookup does not authenticate a caller-provided contract object. The CLI hashes all pinned Git blob bytes before construction; it does not verify Git commit ancestry, source signatures, original archives or binaries. JSON inputs only, no untrusted executable objects; duplicate-key parsing and hostile input/resource limits remain open.

Three separate future judgements must never be conflated: (i) evidence exists for a past experiment; (ii) a specific future operation is authorized and qualified under exact semantics; (iii) its actual result passes independent verification. Neither (i) nor a successful native exit implies (ii) or (iii). A negative claim about absence additionally needs closed-scope evidence. Unknown or excluded capabilities must remain held; reference-only mathematics cannot be promoted to native qualification. Source-only hazards remain source-only.

## 4. Traceability

| Capability | Historical recorded disposition | Modern recorded disposition | Prospective work |
|---|---|---|---|
| runtime | SCOPED_HISTORICAL_JAVA8_CLI_NATIVE | SCOPED_MODERN_JAVA21_CLI_NATIVE | G04.1, G04.6 |
| grammar_admission | SCOPED_ORIGINAL_GRAMMAR_3_6 | SCOPED_ORIGINAL_GRAMMAR_3_6_EFFECTIVE_SPO_SIMPLE | G04.1, G04.3 |
| rewrite_semantics | SCOPED_STRICT_DANGLING_FIXED_POPULATION | SCOPED_STRICT_DANGLING_DYNAMIC_POPULATION | G04.3 |
| compatibility_fixtures | NOT_GENERAL_QUALIFICATION | 33_SCOPED_NATIVE_CASES | G04.3, G04.6 |
| reachable_relation | SCOPED_240_STATES_806_ARCS | SCOPED_1081_STATES_3816_OCCURRENCES | G04.2, G04.4 |
| match_and_morphism | SCOPED_STRUCTURAL_COMPOSITE_WITNESS | SCOPED_DIRECT_SURVIVOR_MAP_AND_TARGET_DIAGRAM | G04.2, G04.3 |
| creator_comatch | NOT_GENERAL_QUALIFICATION | SCOPED_RECONSTRUCTED_NATIVE_CREATOR_WITNESS | G04.3 |
| algebraic_guard | SCOPED_NATIVE_TYPED_GUARDS | SCOPED_NATIVE_OFF_GRAPH_BOOLEAN_IMAGES | G04.3 |
| property_proofs | SCOPED_OBSERVATION_WITH_GENERAL_ENUMERATION_OPEN | SCOPED_REPRESENTATIVE_CENSUS_SOURCE_EXPLAINED | G04.4 |
| temporal_ctl | SIX_N_PROFILE_CELLS | TWELVE_A_RAW_AND_T_PROFILE_CELLS | G04.5 |
| temporal_ltl | FIVE_T_PROFILE_CELLS_AND_ONE_DIAGNOSTIC | FIVE_T_PROFILE_CELLS_AND_TWO_DIAGNOSTICS | G04.5 |
| raw_boolean | SIX_OF_TWELVE_STANDARD_CORRECT | TEN_OF_TWELVE_STANDARD_CORRECT | G04.5, G04.6 |
| fairness | REFERENCE_ONLY_INDIVIDUAL_ACTIONS | REFERENCE_ONLY_ACTION_CLASSES | G04.5 |
| cli | CTL_DIAGNOSTIC_ONLY_LTL_UNQUALIFIED | CTL_DIAGNOSTIC_ONLY_LTL_REJECTED | G04.4, G04.6 |
| product_api | SOURCE_ONLY_EQUALITY_RISK_NATIVE_APPEND | VERIFIED_EQUALITY_HASH_NULL_AND_APPEND_RESTRICTIONS | G04.5, G04.6 |
| production_adapter | NOT_AUTHORIZED | NOT_AUTHORIZED | G04.6, G04.7 |

The exact obligations are carried in the [receipt](g041-research-inventory-receipt.json). In particular: 240-state embedding is not successor-closed; completion must follow restriction; occurrences are not support edges; off-graph algebraic images are not stored nodes; candidate matches, relevant proofs and valuations are distinct; native and reference temporal cells and fairness contracts are distinct. These are inherited findings, not new experiments.

## 5. Future result envelope (design only)

Separate request identity (operation, exact input snapshot, requested semantics, budget and authorized purpose); backend identity (distribution, runtime, raw/effective grammar, configuration, route); result identity (run, local IDs, semantic projection, occurrence IDs); evidence claim (quantifier, carrier, closure/partial scope, evidence kind, checked witness or certificate, independent checker build and input/output pins); and authority decision (versioned policy, reasons, explicit exclusions, freshness). A reported truth value is not a permission. Future gates must specify exact operation-specific admissibility; this step deliberately provides none.

The project Note 001 distinction between represented graph and authoritative artifact, Note 002 immutable snapshot and reconciliation, Note 005 exact encoding and independent result checks, and Note 006 frozen gate motivate this separation. It is an architectural design inference, not a literature-derived theorem about GROOVE.

## 6. Executed checks and open limitations

[Prototype](g041-research-inventory-contract.js) evaluated in V8 against the pinned source manifest: 32/32 exact profile/capability inventory records reproduced, 29/29 targeted rejection controls passed. Exact records include negative/open/mixed dispositions; they are not 32 positive capability admissions. The controls include version/grammar/scope substitution, native fairness and equivalence promotion, authority escalation and malformed request shape. An initial construction attempt incorrectly expected the scope authority flag under modern instead of scopes; rejected before any writes, corrected after rereading the exact manifest. The standalone Node CLI byte-hashing wrapper has not been separately executed. The tests exercise only an evidence lookup, not generic parser/security guarantees, native GROOVE or Graph Engine integration. The source manifest was fetched via GitHub rather than independently reconstructed. No change to prior qualification, workflow limits, official OI ledgers or MDP suspension.

Disposition: PASS_SCOPED_RESEARCH_INVENTORY_CONTRACT. Next: G04.2 typed graph identity and semantic correspondence, including explicit relation-carrier and quotient evidence.
