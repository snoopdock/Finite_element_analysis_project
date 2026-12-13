# MDP-M1d-B08 — Semantic graph representation and core conceptual graph mathematics

2026-12-13 | M1d IN_PROGRESS; research only. Parent 314faa87fd005fc5b863454d5321ea1a7aa8cf9c, frozen main 2c308643cd677ac554170c102f4c5d2613e09b21; stage1 read-only. No implementation, S00/SGFS adoption, OI change or canonical allocation.

## 1. Evidence and scope

- M1A-M-0074: [SG01-LR1-representation-foundations.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR1-representation-foundations.md), 5–57; historical replay not audited; blob 45622295b4c96043a3e21bb04f46c431b3416485.
- M1A-M-0075: [SG01-LR2-formal-semantic-foundations.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR2-formal-semantic-foundations.md), 15–103; source manifest headings only, no primary reread; blob 81fec9601acf509c8a198200310e5eab83a600ea.
- M1A-M-0076: [SG01-LR3-computational-correspondence.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR3-computational-correspondence.md), 5–67,341–356; code not audited; blob f5a85eb0532fc4fa41585215fd6733ea9bc9693a.
- M1A-M-0077: [SG01-three-pass-reconciliation.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-three-pass-reconciliation.md), 1–30 entire reconciliation; blob c60bdac24d593f2bebee6654786f729e41f65ae7.
- M1A-M-0078: [SG02-LR1-conceptual-graphs.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG02-LR1-conceptual-graphs.md), 11–48,98–112; replay not audited; blob b5de1d8d4cd91ebe8689c4f2bd137b6c8b5900ec.
- M1A-M-0079: [SG02-LR2-mathematical-foundations.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG02-LR2-mathematical-foundations.md), 17–94,220–238; code not audited; blob dba11b2ef16d4d0a40b55d8510bc349d689477ea.
- M1A-M-0080: [SG02-LR3-computational-correspondence.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG02-LR3-computational-correspondence.md), 5–50; code not audited; blob b462ed1d4ca79fc9477871a840b466a34aab4b8b.
- M1A-M-0092: [MF-formal-candidates.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/primary-examination/MF-formal-candidates.md), MF-A-0111–0125 setting, statement, proposed relations and limits; reuse 0111–0117, 0118–0125 retained for supplement; other links existence only; blob 41ca05c7a142d17480a1e364ac36058201551842.

SG01 historical LR1 12 fixture families; LR2 analytical; LR3 reused 12 families,38 named checks plus finite loops. SG02 P1 five provisional families; P2 88 assertions reported in R6 review; P3 345 assertions,82 legal comparisons,12 families, repeated original/archival runs not independent. No replay, primary-source reread, fresh hash of original PDF or production adapter verification. Preserve exact source conventions: Chein/Mugnier finite BG/SG positive arity, lower subtype order, ordered slots, compatible explicit coref, top predicate not whole domain, no semantic UNA or ban axioms. Sowa dialects and Woods representation rationale not equivalent to this exact profile. Historical source-discrepancy log retained below. SG-R03 supplemental passes separate; no implicit claim of all source coverage.

## 2. Existing candidate reuse

- MF-A-0111 — Computable canonical form and decidability of equivalence: Selected atomic body and matching SG01/SG02 report; exact source profile retained; PENDING.
- MF-A-0112 — Finite conjunctive-type antichain order and compatible meet: Selected atomic body and matching SG01/SG02 report; exact source profile retained; PENDING.
- MF-A-0113 — Coreference class maps correspond to normalized BG homomorphisms: Selected atomic body and matching SG01/SG02 report; exact source profile retained; PENDING.
- MF-A-0114 — Canonical-model entailment and countermodel duality for positive SGs: Selected atomic body and matching SG01/SG02 report; exact source profile retained; PENDING.
- MF-A-0115 — Finite BG irredundant representatives and retraction: Selected atomic body and matching SG01/SG02 report; exact source profile retained; PENDING.
- MF-A-0116 — Independent relation-occurrence witness fibers give weighted homomorphism counts: Selected atomic body and matching SG01/SG02 report; exact source profile retained; PENDING.
- MF-A-0117 — Finite extensional filtering preserves solutions and exhaustive branching completes search: Selected atomic body and matching SG01/SG02 report; exact source profile retained; PENDING.

MF-A-0118–0125 selected statements also screened, reserved for source-specific next packet rather than counted as reused here. Prior MF-A-0009/0015/0016/0021/0025/0049/0062 remain related foundations; no blanket duplication. SG02 local P1-C1→0116, C2→0113, C3→0114, C4→0117; P2-C5→0112, C6→0115. SG01 canonicalization→0111; function/choice/join and codec scope routed below. Mapping is intake, not proof or claim of exhaustive equivalence. No original record rewrite.

## 3. Local mathematical intake

### MDP-S-B08-01 — Finite relation-to-function characterization and counting

**Type:** Proposition / combinatorics. **Sources:** [M1A-M-0075, 29–41](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR2-formal-semantic-foundations.md#L29); [M1A-M-0076, 56–58](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR3-computational-correspondence.md#L56).

For finite input X of size n and output Y of size m, relation R⊆X×Y is a total function graph iff every row fiber has exactly one element, partial iff at most one. Of 2^(nm) relations, m^n are total functions, (m+1)^n partial functions, (2^m−1)^n have all rows nonempty. Interpret empty product as 1, including n=0. For n=m=2 four total single-valued, five total multivalued, five non-total single-valued, two non-total multivalued. Counting generalization is scoped reconstruction.

**Limits:** Role names alone do not entail function conditions; no actual operator/units/partial evaluator. Historical 16-relation checks not rerun.

**Provisional links (existence only except 0111–0125):** MF-A-0013, MF-A-0055, MF-A-0147. HISTORICAL_OR_SCOPED_EXTENSION; PENDING. Reconcile full prior local and atomic bodies at M1e; retain only distinct obligation for M2.

### MDP-S-B08-02 — Dependent witnesses versus one shared witness: exact finite counts

**Type:** Proposition / quantifier combinatorics. **Sources:** [M1A-M-0075, 73–86](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR2-formal-semantic-foundations.md#L73); [M1A-M-0076, 60–62](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR3-computational-correspondence.md#L60).

For finite nonempty X,Y of sizes n,m, ∀x∃y R(x,y) iff some f:X→Y has graph in R; number of such f is product of row sizes. Number of relations satisfying ∀∃ is (2^m−1)^n. Number satisfying ∃y∀x is 2^(nm)−(2^n−1)^m, by excluding all-full columns. At n=m=2 counts 9 and 7; difference 2. For fixed R with ∀∃, arbitrary f need not be a witness; every f works iff R=X×Y.

**Limits:** General count reconstructed from historical finite example; no full Skolemization or arbitrary fresh-symbol equivalence. Nonempty domains explicit, logical expansion differs from source inversion. Historical loops not rerun.

**Provisional links (existence only except 0111–0125):** MF-A-0036, MF-A-0048, MF-A-0049, MF-A-0116. HISTORICAL_OR_SCOPED_EXTENSION; PENDING. Reconcile full prior local and atomic bodies at M1e; retain only distinct obligation for M2.

### MDP-S-B08-03 — Common witness strengthening and polarity-sensitive contexts

**Type:** Proposition / scoped refinement. **Sources:** [M1A-M-0075, 63–71](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR2-formal-semantic-foundations.md#L63); [M1A-M-0076, 64–66](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR3-computational-correspondence.md#L64); [M1A-M-0078, 46](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG02-LR1-conceptual-graphs.md#L46).

Let U=(∃x P(x))∧(∃y Q(y)), J=∃z(P(z)∧Q(z)). J entails U, not conversely (disjoint nonempty extensions). In a Boolean formula context with one hole, conjunction and negation only, fixed other operands: even negation depth is monotone, odd antitone, by induction. Thus positive replacement of J by U weakens; negative context reverses. Same-assignment duplicate atom is idempotent.

**Limits:** No inference of shared identity merely from independent witnesses. No arbitrary modal context, full Alpha rules or independent evidence from duplicates. Compare SG03/04 records before allocating.

**Provisional links (existence only except 0111–0125):** MF-A-0001, MF-A-0034, MF-A-0049, MF-A-0127. HISTORICAL_OR_SCOPED_EXTENSION; PENDING. Reconcile full prior local and atomic bodies at M1e; retain only distinct obligation for M2.

### MDP-S-B08-04 — Exact-image reflection and extension-field collisions

**Type:** Proposition / codec scope. **Sources:** [M1A-M-0076, 17–33](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR3-computational-correspondence.md#L17); [M1A-M-0077, 15](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-three-pass-reconciliation.md#L15).

For E:X→Y injective and D defined on exact image E(X), D(E(x))=x and E(D(y))=y there. If a permissive D ignores an extra field on y outside E(X), left-inverse on X does not imply reflection on the accepted domain. Example encoded row (id,value) versus (id,value,extra); same decoded pair, distinct input. For exact-image admission, validate y and compare E(D(y))=y in declared equality.

**Limits:** Not requirement that every extension be refused: lossless opaque extension or explicit limited projection distinct. Shared validator not independent verifier. Structural equality not byte equality or provenance.

**Provisional links (existence only except 0111–0125):** MF-A-0009, MF-A-0015, MF-A-0016, MF-A-0062. HISTORICAL_OR_SCOPED_EXTENSION; PENDING. Reconcile full prior local and atomic bodies at M1e; retain only distinct obligation for M2.

### MDP-S-B08-05 — Sort-tagged identity and nullary relation boundary

**Type:** Definition / scoped carrier refinement. **Sources:** [M1A-M-0074, 17–43](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR1-representation-foundations.md#L17); [M1A-M-0075, 59–61](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR2-formal-semantic-foundations.md#L59); [M1A-M-0076, 21–31](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR3-computational-correspondence.md#L21).

Inject each finite sort-tagged ID pair (sort,id) into physical carrier keys using disjoint reserved prefixes or structured pairs; identical raw IDs in two sorts need not collide. General relation signature arity maps into N0; a nullary predicate occurrence has empty ordered argument tuple and cannot be stored as an ordinary binary edge under exact stipulated binary profile. Incidence may retain its record vertex with zero slots only if admitted grammar allows.

**Limits:** Chein BG/SG vocabulary still positive arity; no modification of source profile. Not a theorem that graph encodings cannot encode nullary relations. Actual key/namespace/schema mapping pending.

**Provisional links (existence only except 0111–0125):** MF-A-0015, MF-A-0016, MF-A-0062, MF-A-0113. HISTORICAL_OR_SCOPED_EXTENSION; PENDING. Reconcile full prior local and atomic bodies at M1e; retain only distinct obligation for M2.

### MDP-S-B08-06 — Selection versus assertion role nonrecoverability

**Type:** Counterexample / source correspondence. **Sources:** [M1A-M-0075, 43–55](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR2-formal-semantic-foundations.md#L43); [M1A-M-0074, 14,30](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR1-representation-foundations.md#L14).

Given same object a and truth of P(a),Q(a), three source acts (select using P and assert Q; select using Q and assert P; record both independently) may flatten to same fact set {P(a),Q(a)}. Distinct selection/assertion observation is nonconstant on this projection fiber, so no deterministic reconstruction from flattened set on that domain.

**Limits:** Reuse MF-A-0009 factorization core. Not full presupposition, intensional semantics or factual inference; shared referent stipulated, no source identity from equal denotation.

**Provisional links (existence only except 0111–0125):** MF-A-0009, MF-A-0014, MF-A-0024, MF-A-0038. HISTORICAL_OR_SCOPED_EXTENSION; PENDING. Reconcile full prior local and atomic bodies at M1e; retain only distinct obligation for M2.

### MDP-S-B08-07 — Fixed-signature role reconstruction and metadata dependence

**Type:** Proposition / observation transport. **Sources:** [M1A-M-0074, 49](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR1-representation-foundations.md#L49); [M1A-M-0076, 24,33](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR3-computational-correspondence.md#L24); [M1A-M-0075, 59–61](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR2-formal-semantic-foundations.md#L59).

If role sequence is a fixed function of (signature version,predicate,slot index), role annotation is reconstructible from these fields alone. If versions differ in role assignments while projected predicate/slot payloads agree, omitting version may destroy that recoverability. Therefore explicit role-field deletion is lossless only relative to retained signature context and declared observation.

**Limits:** Scoped factorization extension; no multilingual semantics, actual version mapping or schema migration. Do not infer irrecoverable loss solely from absence of redundant labels.

**Provisional links (existence only except 0111–0125):** MF-A-0009, MF-A-0015, MF-A-0062. HISTORICAL_OR_SCOPED_EXTENSION; PENDING. Reconcile full prior local and atomic bodies at M1e; retain only distinct obligation for M2.

### MDP-S-B08-08 — Canonical model counterexample when universal-top semantics changes

**Type:** Counterexample / profile boundary. **Sources:** [M1A-M-0078, 32–36](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG02-LR1-conceptual-graphs.md#L32); [M1A-M-0079, 51–65](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG02-LR2-mathematical-foundations.md#L51).

In source positive SG semantics the extra z in D=C_H∪{z} has no concept predicate membership, even top. If instead top is required to denote entire nonempty domain, empty H entails query ∃x top(x), though no concept map from the one-node query into empty H exists. Thus canonical homomorphism completeness cannot be transferred unchanged to that stronger interpretation.

**Limits:** Refinement of MF-A-0114, not a refutation of source theorem. Syntax bans and marker compatibility do not establish semantic disjointness/UNA. No general FOL claim; source discrepancies retained.

**Provisional links (existence only except 0111–0125):** MF-A-0114, MF-A-0112, MF-A-0050, MF-A-0045. HISTORICAL_OR_SCOPED_EXTENSION; PENDING. Reconcile full prior local and atomic bodies at M1e; retain only distinct obligation for M2.

### MDP-S-B08-09 — Ordinary versus normalized target matching and class-witness lift

**Type:** Counterexample / scope refinement. **Sources:** [M1A-M-0078, 25–26](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG02-LR1-conceptual-graphs.md#L25); [M1A-M-0079, 39–59](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG02-LR2-mathematical-foundations.md#L39).

Query one named concept with unary r,s; target has two same-marker occurrences in one coref class, one incident to r and other to s. No ordinary raw occurrence map matches both, but normalized class map does. Factoring assignment through q:C→C/coref gives bijective entity assignments, not bijection with arbitrary original node mappings. Preserve class member map and original relation occurrence IDs.

**Limits:** Reuse 0113/0114; specific discriminator and witness transport boundary. No destructive merge or inference of equality from names outside declared profile.

**Provisional links (existence only except 0111–0125):** MF-A-0113, MF-A-0114, MF-A-0062. HISTORICAL_OR_SCOPED_EXTENSION; PENDING. Reconcile full prior local and atomic bodies at M1e; retain only distinct obligation for M2.

### MDP-S-B08-10 — Occurrence-map counts with injectivity restrictions

**Type:** Proposition / counting extension. **Sources:** [M1A-M-0079, 67–69](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG02-LR2-mathematical-foundations.md#L67); [M1A-M-0080, 17–21](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG02-LR3-computational-correspondence.md#L17).

For fixed legal concept map f and compatible target relation fibers W_r(f), unconstrained full-map count is product |W_r|. With injective relation map, exact count is number of systems of distinct representatives: sum over tuples ∏_r indicator(s_r∈W_r) times indicator(all s_r distinct), equivalently permanent of square 0/1 compatibility matrix when sizes equal. Two query duplicates and two identical target choices give 4 unconstrained, 2 injective, 1 concept projection. If fewer targets than queries then injective count zero.

**Limits:** New scoped counting reconstruction; no algorithmic performance claim, general Hall theorem qualification or independent evidence from duplicates. Concept injectivity separately restricts f; extra constraints may couple choices.

**Provisional links (existence only except 0111–0125):** MF-A-0020, MF-A-0021, MF-A-0116. HISTORICAL_OR_SCOPED_EXTENSION; PENDING. Reconcile full prior local and atomic bodies at M1e; retain only distinct obligation for M2.

### MDP-S-B08-11 — Local consistency is not global satisfiability

**Type:** Counterexample / matcher certificate. **Sources:** [M1A-M-0080, 11,17–27](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG02-LR3-computational-correspondence.md#L11).

Three variables with domain {0,1}, pairwise disequality on cycle of length 3: every value has a local supporting tuple in each incident constraint; stable local domains nonempty, but no global assignment. This is equivalently hom from directed 3-cycle to loopless directed 2-cycle with both directions. Exhaustive branch search can establish nonexistence; local fixed point cannot.

**Limits:** Existing 0117 covers filtering core; preserve minimal discriminator and explicit initial empty isolated-domain check. No general CSP tractability/solver qualification. Historical 3 DFS events and budget-1 cutoff not rerun.

**Provisional links (existence only except 0111–0125):** MF-A-0117, MF-A-0025, MF-A-0043. HISTORICAL_OR_SCOPED_EXTENSION; PENDING. Reconcile full prior local and atomic bodies at M1e; retain only distinct obligation for M2.

### MDP-S-B08-12 — Witness mode, projection and coverage are separate result contracts

**Type:** Formalization / scope extension. **Sources:** [M1A-M-0080, 19–27,45–49](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG02-LR3-computational-correspondence.md#L19).

For finite witness set W and projection π, complete full enumeration yields π(W); complete projected enumeration does not determine W or |W| when fibers may vary. A checked witness in partial S⊆W proves nonemptiness even if S≠W; empty S at cutoff proves nothing about W. ONE, PROJECT and ALL modes require distinct completeness contracts. A projected answer without witness does not supply an occurrence-level receipt.

**Limits:** Prior MF-A-0025 and 0116 reused; no automatic negative claim from stop, malformed input, or empty budget. PROJECT historical reference omitted per-answer full receipts. Actual parser, independent checker and resource enforcement pending.

**Provisional links (existence only except 0111–0125):** MF-A-0025, MF-A-0116, MF-A-0117, MF-A-0014. HISTORICAL_OR_SCOPED_EXTENSION; PENDING. Reconcile full prior local and atomic bodies at M1e; retain only distinct obligation for M2.

### MDP-S-B08-13 — Irredundant core versus occurrence-aware canonicalization

**Type:** Open research profile. **Sources:** [M1A-M-0079, 71–73](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG02-LR2-mathematical-foundations.md#L71); [M1A-M-0080, 47–49](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG02-LR3-computational-correspondence.md#L47); [M1A-M-0074, 47](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG01-LR1-representation-foundations.md#L47).

Finite BG mutual hom gives a preorder quotient and unique irredundant representative up to isomorphism under source assumptions (0115); distinct original occurrence graphs can have isomorphic cores. A canonical form for a decidable equivalence (0111) identifies equivalence classes, not all source identities. Core calculation, provenance-preserving views and actual representation canonicalization require distinct objectives.

**Limits:** Defer general core algorithms, source proof/complexity and practical canonical serialization until required; no new source theorem, destructive simplification, or efficiency claim.

**Provisional links (existence only except 0111–0125):** MF-A-0111, MF-A-0115, MF-A-0060, MF-A-0062. DEFERRED_RESEARCH_PROFILE; PENDING. Select concrete core/canonicalization need and independently review full theorem and provenance obligations.

## 4. Source discrepancies and residuals

- M1A-M-0075, 88–94: Historical Sowa City/Boston prose/figure and city/City casing discrepancy, no fresh primary collation. Positive arity toy profile vs general nullary distinct.
- M1A-M-0076, 17–25,341–355: Historical first-pass unknown-field/cross-sort key gaps, strengthened shared validation not independent verifier; no actual backend or raw archive revalidation.
- M1A-M-0079, 75–84: Preserve source-reported canonical dummy omission, repeated implication label, attr(x,Small) vs attr(y,Small) mismatch, literal formula equality vs equivalence, existential assignment qualification and proof-step omissions. No new author-confirmed errata.
- M1A-M-0080, 7,17–27: Historical page image access failure, isolated empty-domain check, bounded event counter excludes wall-clock/memory; replay not performed.
- M1A-M-0077, 3–9,29–30: Historical BLOCKED integration text retained; later recovery of report blobs confirmed by frozen reads, not original raw-byte fidelity.

## 5. Coverage

7 reuse decisions,13 local groups (12 queued,1 deferred); G129 + L129 + S107=365 provisional groups before deduplication. Seven new manifest IDs with reading (one full for intake, six partial), cumulative81 (44 full for intake,37 partial);91 unread semantic texts,51 linked evidence deferred;106 cross-routed L/S and239 G residuals unchanged. Exact B07 packet allocation updated by removing seven newly read IDs only. SG-P01 six unread texts remain. All169 atomic and452 historical preserved. No new proof, qualification, source closure or production change. Next B09 SG-R03 supplemental research and archival/crosswalk residuals. [Machine-readable ledger](M1d-B08-semantic-items.json).
