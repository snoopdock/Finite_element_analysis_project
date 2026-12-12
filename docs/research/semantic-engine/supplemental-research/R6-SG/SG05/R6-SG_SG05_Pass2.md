# R6-SG — SG05 Pass 2: formal restorability and evolution semantics

2026-12-12. Status COMPLETE_WITHIN_SCOPE; independent qualification PENDING. Research profile SG05-P2-FIXED-NAMED-v0. SG-R05 Alpha source audit separate and deferred. No SG06 initiation, canonical MF promotion, production code or official OI changes.

## 1. Sources and sequence

Independent source examination first: Baget & Mugnier (2002), Extensions of Simple Conceptual Graphs: The Complexity of Rules and Constraints, JAIR 16, 425–465, DOI 10.1613/jair.918, accessible 41-page journal-layout arXiv copy https://arxiv.org/pdf/1106.1800; §§6–7, Definitions 13–14, Property 8, Properties 11–12, Theorems 12/14, Table 1. PDF screenshot attempts for pages 22,25,31,32 failed, so text-based source collation only. Original HAL raw PDF not reopened. Chein & Mugnier, Graph-based Knowledge Representation (Springer copyright 2009, DOI 10.1007/978-1-84800-286-9), supplied 427-page copy SHA256 498a8fa8050f5e4957d3dd406cad161b9655baefdc9da31226178dd0df3c25f4 reverified. Reopened Chapter 11 §§11.3–11.4 printed pp.322–327, Defs.11.3–11.5, Props.11.7–11.10; visually inspected pp.324 and 327 (PDF pages 328 and 331). Fig.11.11 gives an unrestricted-rule counterexample to the converse of Thm.11.6; Property 11.9 and Thm.11.7 recover correspondence with finite expansion. Do not transfer generic graph core semantics directly to named atom sets. Reopened local P1 report and script; P1 rerun by P2. After mathematical reconstruction and experiment, ScholarGPT exact DOI lookups returned OpenAlex W1887871432 (2002 JAIR paper) and W4250976236 (book electronic record 2008; supplied edition copyright 2009). ScholarGPT is bibliographic verification; LS analysis by assistant on read sources, not independent reviewer or full proof oracle. No new core sources.

## 2. LS2 — critical inquiry

1. Is repair of initial violations sufficient? No: new triggers can arise; all derivable states and their outstanding violations matter.
2. Does closure equivalence imply interchangeable state evolution? Only under the specified closure quotient and preserved rule group/validation semantics.
3. Does finite expansion imply efficient matching or separately terminating rule sets imply combined termination? Neither in general; bounded arity and fixed inventory yield a narrower termination argument.

## 3. LS4 — definitions and mathematical setting

Let U be a fixed finite ground atom universe over explicitly declared D={a,b}, unary A,B,C and binary R,S (14 atoms). Named elements distinct by chosen model, not a global UNA claim. Facts F⊆U, rules R and E positive range-restricted grouped bodies/heads with all head variables bound by body, no new individuals, no deletion. Empty body with ground head allowed, nonempty heads by selected grammar. A positive constraint has trigger T and obligation O, and each matching trigger binding θ must have an extension η matching T∪O. A negative constraint prohibits a full T∪O match. Bound constraint variables may range over existing D; they do not create individuals. Same assignment across all occurrences, ordered roles. Constraints check a complete declared state; not new inference authority. No generic core computation, equality, type hierarchies, incomplete extraction-as-model, modal or general existential rules.

Define L_R(F)=least R-closed superset of F under positive ground firings, each firing F→F∪Hθ. Monotone, inflationary, idempotent closure operator. For every R-reachable G, F⊆G⊆L_R(F) and L_R(G)=L_R(F). Proof: induct on each firing for containment, monotonicity gives L_R(F)⊆L_R(G), idempotence gives reverse. Finite productive schedule exists from any G; ≤|U\G| additions, not bound on all matching work. Every derivable closed state equals L_R(F). Distinguish inference closure from optional evolution reachability.

## 4. LS8 — mathematical reconstruction

### A. Restorability equivalence (fixed named profile)

A violation at G is indexed by constraint and complete trigger binding (negative case grouped by trigger, with at least one forbidden extension). R-restorable means some R-descendant no longer has that same violation. In this monotone named setting triggers persist and fixed-binding positive extensions persist once present, negative forbidden extensions persist forever. For G reachable from F, its closure is L=L_R(F). Thus a violation is restorable iff absent at L. If L satisfies all constraints, every violation at every reachable G can be restored by deriving L. Conversely if L violates a constraint, L is reachable and has no further productive R-step, so that violation is not restorable. Therefore SRC-style consistency iff C(L). Corresponds to source Property 8 and book Property 11.9 under source finite expansion/core conditions, not a proof of arbitrary core transport. Counterexample: F={A(a)}, R={A→B}, constraints A⇒B and B⇒C. Initial violation restored by B, but B⇒C then irreparable; C(L) false. With B→C added, global restoration succeeds even though initial and intermediate raw states violate constraints. Do not impose SEC raw-state gates on inference prefixes.

### B. Positive range-restricted constraints as rules — exact scope

For positive constraints with Var(O)⊆Var(T), regard each as a positive rule K. C(L_R(F)) iff L_R(F) is closed under K iff L_{R∪K}(F)=L_R(F). Both inclusions follow from leastness and rule-set inclusion. This is a diagnostic comparison, not authorization to assert missing facts. Existential obligations are different: A(x)⇒∃y R(x,y) is satisfied by one edge per triggering x; replacing by all possible y-conclusions is stronger. Arbitrary generic graph constraint semantics uses core/projection and source Fig.11.11 shows failure outside finite expansion; no blanket equivalence claimed. Tests only range-restricted positive constraint subsets.

### C. Grouped inference versus grouped evolution

For unrestricted positive inference, split every head H into singleton heads sharing body and bindings. Closed-state families are identical, hence least closures equal. Evolution with checks on each admitted state differs: C(a) initial, grouped C(x)→A(x)∧B(x), obligations A⇒B and B⇒A. Grouped action valid, split actions each violate one obligation before other can fire; reachable valid states 2 vs 1. If A→B is authorized inference, an evolution C→A can succeed under SREC-style closure validation; it does not succeed under raw SEC gate. This shows profile and grouping matter, not a contradiction of Horn equivalence. Preserve transition receipt (one grounded complete head), do not impose arbitrary checking within it.

### D. Saturation quotient of constrained inference/evolution (our reconstruction)

Raw SREC-style RE step: from consistent G, take any R-derived P, fire one grouped E instance with Bθ⊆P, obtain H=P∪Hθ, require C(L_R(H)). Initial state must satisfy C(L_R(F)). Define normalized states X=L_R(G), and transition X→Y=L_R(X∪Hθ) when Bθ⊆X and C(Y). Ignore stuttering transitions (Y=X) for reachability. Every raw step yields normalized step or stutter: L_R(P)=X, Bθ⊆P⊆X, and L_R(P∪Hθ)=L_R(X∪Hθ) by monotonicity/idempotence and P⊆X⊆L_R(P∪Hθ). Conversely a normalized enabled step can be realized from any raw representative G by first deriving X, then firing that same E instance, checking the successor closure; iterate inductively. Therefore reachable saturated states equal {L_R(G):G reachable under raw RE}; any positive query evaluated after inference has same existential reachability. Zero-step path included only if consistent. This does not identify histories, raw occurrence states, action costs, proof counts or constraints evaluated at every raw inference prefix. Does not apply to nonmonotone inference, deletions, fresh witnesses, raw observation gates, bounded-step costs or source graph cores without separate correspondence. At most 2^|U| state sets; any productive normalized path length ≤|U|−|L_R(F)|; total reachability can still be exponential. No completeness claim for general FREC.

### E. Negative-only endpoint safety

Negative forbidden-pattern violation persists under additions. Hence a finite additive path with final state satisfying all negative constraints has all earlier states satisfying them. For normalized SREC use monotonicity of L_R. Not true for positive constraints (grouped/split counterexample). Endpoint check does not replace transition legality or completeness of enumerating alternatives. If checking mixed constraints, inspect each declared boundary.

### F. Exact least closure receipt and negative coverage

Sound trace with correct initial obligation, each full substitution and exact productive head delta gives target C⊆L; complete grounded-rule check and F⊆C gives L⊆C. Together equality. A sound prefix is not saturated; a closed unsupported superset not necessarily reachable. P2 implements independently coded set replay against bitmask scheduler, exact premise/target pins, explicit integer/range guards; nine malformed steps, wrong target/start, partial receipt tested. Still shared vocabulary and variable enumeration, no standalone canonical serialized decoder or cryptographic proof. Rule closure failure witness (enabled missing atom) differs from inconsistency witness; a negative reachability certificate would need initial state coverage and all admitted successors plus no goal, deferred P3. A resource cutoff must remain UNKNOWN, not negative or saturation.

### G. Complexity source collation

SG-R07 Property 12 assumes bounded relation arity and range-restricted rules, proof-length bound under productive normalizing applications. Theorem 12: SR deduction NP-complete, SRC consistency/deduction Π₂^P-complete, SEC/SREC deduction Σ₃^P-complete. Theorem 14: for range-restricted rules and negative constraints SRC consistency coNP-complete, SRC deduction DP-complete, SEC/SREC deduction Σ₂^P-complete. Proof membership: inconsistency certificate = productive derivation plus forbidden match (NP); consistent deduction = NP goal derivability ∩ coNP absence of forbidden derivation, i.e. DP. Hardness source uses empty rule-set cases, SAT/UNSAT reduction; not independently rederived. Printed p457 summary prose incorrectly labels SRC consistency as falling to DP, while theorem and Table 1 p459 report coNP for consistency, DP for deduction. Apparent textual error, not author-confirmed erratum; visual source collation failed. Source book p327 Thm.11.9 agrees with general range-restricted classification; Property 11.10 warns separate finite expansion does not imply union. Our fixed finite atom cap does not establish any asymptotic hardness class; growing inventory can have exponentially many state sets, even with polynomial productive path length. No proof of all complexity reductions or general finite expansion criterion.

## 5. LS5 — responsibility mapping

Declared finite vocabulary/domain → exact grouped matching → justified productive R-closure → separate closure/derivation checks → consistency of saturated view → grouped E transition → recompute R-closure and verify constraints at next admitted boundary → search for goal, or prove exhaustive coverage. Keep structural backend separate from logical and remediation authority. Raw SEC mode is a distinct operation, not a less optimized implementation of SREC. Normalization receipts must map state classes back to actual actions and raw evidence. Do not claim actual repository defect.

## 6. LS9 — scope, experimental and source assumptions

Approved cap 12 named families, ≤6 templates per rule system (combined R/E cases ≤4; diagnostic added constraints at most four), ≤32 atoms; actual 14, D two. 64 unary seed subsets crossed with 6 inference profiles and 5 constraint profiles = 1,920 configurations; crossed additionally with 4 evolution profiles = 7,680. Reuse 12 P1 family names; expanded variants within bounded finite profile. Not exhaustive over all possible rule systems or all 14-atom states. Additional 256 existential-obligation relational cases. Bitset and explicit reachability share ground compiler; independent direct set constraint and replay oracles share schema and variable enumeration. Counts dependent, not independent samples. No full core/typed projection or proof of code correctness. No exact inference/evolution proof count preservation, arbitrary decoder, external source figures, complete complexity proof or actual backend. Added research choice: normalized closure classes and raw RE definition-level exhaustive reachability, no silent architecture adoption. SG-R05 not resumed.

## 7. Executed experiment

SG05_P2_restoration.py, SG05_P2_results.json. Python 3.13.5, standard library. Two executions byte-identical P2 JSON. P1 regression ran in disposable directory each time, confirmed 2,229 assertions PASS (not byte comparison to P1). P2 38,519 assertions PASS. All 12 families retained. Counts: F01 16, F02 192, F03 16, F04 5, F05 1920, F06 1920, F07 1152, F08 1933, F09 4096, F10 2304, F11 1922, F12 23043. F12 7,680 configuration comparisons with three checks each plus three targeted checks. Raw reachable-state closure images matched normalized reachable sets exactly. Cumulative SG05 40,748 assertions (count P1 once). Not combined with separate SG-R05. Reproduction: place P1 and P2 scripts together, python SG05_P2_restoration.py SG05_P2_results.json.

## 8. Provisional mathematical findings and OI routing

No new canonical IDs. Previous canonical register 136 candidates and 452 historical groups retained subject to live read-back; all new local keys pending.

| Local key | Scoped claim | Proposed existing routes |
|---|---|---|
| SG05-P2-MF01 | Closure invariance across inference-derived states | MF-A-0041,0042,0123 |
| SG05-P2-MF02 | Every fixed-binding violation restorable iff absent at least closure; global equivalence | MF-A-0123,0124 |
| SG05-P2-MF03 | Range-restricted positive constraint diagnostic by closure comparison | MF-A-0042,0052,0124 |
| SG05-P2-MF04 | Grouped versus split inference/evolution and authorized restoration boundary | MF-A-0092,0094,0122,0124 |
| SG05-P2-MF05 | Exact saturated-state quotient of raw RE reachability | MF-A-0042,0092,0123,0135 |
| SG05-P2-MF06 | Negative endpoint safety on additive paths; exact trace vs closure coverage | MF-A-0042,0092,0124,0135 |
| SG05-P2-MF07 | Complexity, finite path length and reachability/unknown boundary | MF-A-0025,0036,0117,0123 |

OI01 source figure/raw collation and complexity reductions (MRB-010); OI02 exact typed/core restorable binding transport (MRB-010, CRB-002); OI03 standalone proof/grounding/negative coverage checker (MRB-010, OI-09/13/14); OI04 arbitrary existential constraint heads and broader finite expansion conditions (MRB-001/005/010, OI-15 C7); OI05 quotient applicability under history/cost/nonmonotone edits and grouping authority (MRB-010, CRB-007, OI-05/07/15); OI06 resource accounting and unknown outcomes (MRB-001/005/010, OI-02/03/06/08/11); OI07 cumulative 21-candidate reconciliation after P3 and actual adapter/source-consumer census (MRB-010, CRB-002/004/007). All keys prefixed SG05-P2-. Research routing only, no official OI allocation/closure. P3 should focus on independently replayable positive paths and complete negative reachability certificates, complete successor coverage and tamper rejection. No SG06 until separate continuation.
