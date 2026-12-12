# R6-SG — SG05 Pass 3: finite RE certificates and computational correspondence

2026-12-12 | COMPLETE_WITHIN_SCOPE (research) | independent qualification pending | SG06 not initiated. Profile `SG05-P3-FIXED-NAMED-CERT-v0`. SG-R05 deferred separately. Research documentation on main; engineering target stage1/section-uuids. No implementation admission, QF/S00, official OI change or canonical ID allocation.

## 1. Source and baseline examination

- SG-R07: Baget, J.-F. and Mugnier, M.-L. (2002), Extensions of Simple Conceptual Graphs: The Complexity of Rules and Constraints, JAIR 16, 425–465, DOI 10.1613/jair.918. Reopened journal-layout arXiv text https://arxiv.org/pdf/1106.1800, Property 8–10 (pp.449–450), Properties 11–12 and Thm.12 (pp.452–453), Thm.14 (pp.455–456). Screenshot request p.459 failed; publisher PDF endpoint also inaccessible. Do not claim raw or visual collation. Source scope includes typed projection and irredundant BGs, not the exact finite named tuple-set implementation. Preserve prior apparent p.457 inconsistency label typo; not author-confirmed erratum. No independent full hardness reductions.
- SG-R03: Chein, M. and Mugnier, M.-L., Graph-based Knowledge Representation (Springer 2009, electronic publication 2008), DOI 10.1007/978-1-84800-286-9. Directly reopened supplied 427-page PDF, SHA256 498a8fa8050f5e4957d3dd406cad161b9655baefdc9da31226178dd0df3c25f4. Read Ch.11 Definition 11.5 p.326, Properties 11.9–11.10 pp.324/327, rendered PDF pages 328/331 and inspected them. Figure 11.11 and Property 11.8 show that arbitrary FRC consistency cannot be replaced by rule-translation agreement. Definition 11.5 requires initial and each post-evolution world consistent under R; inference may precede E. Separate finite expansion sets do not establish finite expansion of union. No broad unrestricted chase extension.
- Reopened actual SG05 P1/P2 reports, scripts and JSONs. Prior P2 proofs of closure invariance, restorability, constraint diagnostic and normalized reachability are reused with explicit fixed named profile. Re-executed P2 (which executes P1); P2 JSON matched archived bytes, P1 2,229 checks, P2 38,519 checks. P1 byte comparison not claimed.
- Supplementary only (not additional core source lineage): Padon, O., Immerman, N., Shoham, S., Karbyshev, A., Sagiv, M. (2016), Decidability of Inferring Inductive Invariants, POPL, 217–231, DOI 10.1145/2837614.2837640. Read introduction and overview via https://people.cs.umass.edu/~immerman/pub/popl16.pdf, visually inspected first page. Conditions of initiation, consecution and safety; restricted invariant-language inference distinct from general safety. No claim reproducing their well-quasi-order results.

ScholarGPT used after independent reconstruction and experiments: exact DOI records W1887871432 and W4250976236; additional search `model checking inductive invariants reachability Bradley`, 15 returned records, selected Padon et al. W2296031223, DOI matched publisher paper. One off-topic preliminary DOI lookup excluded, no reliance. ScholarGPT retrieval provides scholarly identity and discovery, not independent checking of our mathematical proof. LS2/4/5/8/9 applied to inspected source material.

## 2. LS2 — Critical inquiry

1. Does a checked path establish the actual obligation? Only with externally pinned initial state, vocabulary, complete R/E/C inventory and target; a valid derivation of a different problem gives no such authority.
2. Does exhausting a finite search prove nonreachability? Only if complete successor coverage is justified, initial consistency verified, and every covered state lacks the goal. Budget exhaustion or a rejected receipt does not imply nonreachability.
3. Must a negative certificate enumerate exactly the reachable set? No. A goal-free inductive overapproximation suffices; exact reachable set is one possible witness. Searching a restricted symbolic invariant language may fail even when a safety property holds (Padon et al., §1). No general efficient or symbolic certificate algorithm claimed.

## 3. LS4 — Setting and distinctions

D={a,b}; five predicate symbols A,B,C unary, R,S binary; U contains 14 ordered ground atoms. Fixed named (distinct designated individuals), finite complete relational interpretation of a fact-set state, no types, generic cores, negation in rule bodies, new individuals, or deletion. R and E each consist of grouped positive range-restricted rules, at most six templates combined. Positive constraint (T,O) has universal triggering assignments and existential extension assignments; negative forbids a whole match. Empty body has one empty binding; empty positive goal true; empty negative forbidden pattern violates every state. Goal Q is a positive existential conjunction; ordered pegs and shared variable assignment preserved.

Closure L_R(F) is least additive fixpoint. Normalized state X is closed and C-consistent. X0=L_R(F0); require C(X0) before any path, including a zero-step path. For each enabled grouped E ground instance b⊆X, form Y=L_R(X∪h); admit iff C(Y). Ignore self-loops in generation (no reachability change), but verifier coverage includes them. Distinguish SREC/FREC-inspired saturation-gated boundary from raw SEC boundary, not interchangeable. Use P2 quotient theorem to relate raw R-prefix/E steps to normalized state reachability. Factual incompleteness or out-of-profile behavior invalidates this relation.

## 4. LS8 — Mathematical propositions and proof obligations (our reconstructions)

### 4.1 Exact closure certificate

A certificate for proposed S=L_R(F) pins the input and includes productive R steps with complete binding, exact head delta h\\X and no other edit. Replay proves F⊆S⊆L_R(F) inductively. Verify every grounded rule whose body matches S has its entire head in S; then S is closed and contains F, implying L_R(F)⊆S. Equality follows. Closed unsupported supersets and derivable unsaturated prefixes do not suffice. This reuses earlier MF-A-0041/0042,0135, not a new general fixpoint theorem. Checker's independent tuple-set enumeration does not trust a submitted ground table or list of enabled rules.

### 4.2 Positive path certificate

A certificate for reachability supplies exact initial closure trace, then a finite sequence of grouped E steps with rule index, total binding, nonempty exact ground head delta, exact predecessor and target, and R closure trace for every successor. Verify C at X0 and every Y, and a final consistent goal substitution. A zero-step path is allowed. By exact closure and action replay, each step is a normalized transition; induction gives admissible path, and goal binding gives satisfaction. By P2 raw/normalized correspondence this proves existence of a raw RE evolution in the stated profile. Conversely if such a path exists, remove normalized stutters, choose exact finite productive closure traces and final binding; certificate exists. Not preservation of raw action cost, derivation history or number of matches. This is existence of an admissible path, not authorization to execute a remediation.

### 4.3 Negative cover certificate

Let V be all saturated C-consistent subsets of U. For consistent X0 and goal predicate q, a cover K⊆V must satisfy:

1. X0∈K (initiation).
2. ∀X∈K: ¬q(X) (goal exclusion).
3. ∀X∈K,∀ grounded E instances b⊆X: if Y=L_R(X∪h) satisfies C, then Y∈K (consecution).

Induction on finite path length gives Reach(X0)⊆K. Since K contains no goal, target unreachable. Conversely if no admissible path reaches goal, exact finite reachable set satisfies all conditions. Thus for an admitted initial state, existence of explicit finite cover is equivalent to unreachability. Initial inconsistency receives a distinct verified disposition; do not allow empty cover to bypass initiation. Empty path with a true goal is reachable only if initial closure is consistent. Every enabled instance must be checked, not merely one successor per rule, one sampled substitution, or every edge in a submitted edge list. Inadmissible successors need not be included, but exclusion is justified by independently checking C on their exact closures. A nonproductive enabled action yields self-loop and cannot affect goal reachability; checker includes it in closure requirement. Goal exclusion is finite closed interpretation nonmatch, not arbitrary FOL negation or factual absence in partial extraction.

Example: R empty, F={A(a)}, E A(x)→B(x), Q=C(a), no constraints. Exact reachable set K0={{A(a)},{A(a),B(a)}}. K1=K0∪{{A(a),B(a),B(b)}} is a strict, goal-free successor-closed overapproximation (extra B(b) cannot be generated). Both verify, even though K1 is not an exact reachable-set certificate. K={initial} fails since legal successor omitted. This is the finite explicit version of initiation, consecution and safety; established general principle from inductive invariants, not novel general theorem. SG05 contribution: specialize transition relation to grouped evolution plus exact saturation and C-gate; checker recomputes coverage from source templates. No claim that explicit covers are always smaller, efficient, minimal or suited to history/cost objectives.

### 4.4 Distinct verdicts and proof authority

`VERIFIED_REACHABLE`, `VERIFIED_UNREACHABLE`, `VERIFIED_INITIAL_INCONSISTENT`, `REJECTED`, `UNKNOWN_BUDGET`. First three bind to externally declared problem via SHA-256 of deterministic JSON encoding, not an authenticated signature or defense against changing the trusted problem. Rejected receipt is not a decision about underlying goal. Budget exhaustion is epistemic/operational, not a false result. Byte cap and checker grounding/step ticks limit selected work, not total time/memory: parsing, validation, hashing, set size, cost of individual operation and generator search are not fully metered. No production resource security claim. Canonicalization uses sorted JSON keys and a fixed versioned atom order, not full semantic canonicalization; changes to redundant or reordered templates can change digest by design. Loader refuses duplicate JSON keys, nonfinite constants, invalid field sets, booleans masquerading as integers, invalid masks, wrong bindings, and out-of-profile rules. Native source graph encoding and actual repository proof-obligation authority remain open.

### 4.5 Complexity and scalability

For m=|U|, ≤2^m candidate state sets, at most m−|X0| productive normalized transitions per path. Six independent enabled empty-body ground evolution rules adding six distinct unary atoms give exactly 64 reachable states; query R(a,b) unreachable, all 64 in enumerated cover. Removal of deepest state rejected. This realizes exponential family 2^k in k independent actions (our finite example k=6); proof by subset selection, each action independently executable, no other atoms reachable. Exponential explicit cover size is a worst-case for exact enumeration, not lower bound for all negative proof languages. A symbolic invariant could simply forbid R atoms and use other permitted predicates as needed; not implemented. Pinned positive paths can be short while successor-space and negative proof checking large. Source Thms.12/14 are combined-complexity classifications for their native models; fixed m experiment establishes no asymptotic hardness. With positive obligations, endpoint satisfaction alone does not establish intermediate admissibility; negative endpoint monotonicity only in additive negative-only profile. The 64-state cover example also provides a baseline for comparing future invariant compression, not backend performance ranking.

## 5. LS5 — Responsibility mapping

Pinned instance → structural rule/constraint admission → generator (bitmask grounding and BFS) → serialized PATH / COVER / INITIAL_INCONSISTENT → independent tuple-set checker → exact closure / rule deltas / C gates / goal or coverage → verified verdict or rejected/unknown. For COVER, no generator trace or claimed list of edges accepted as coverage evidence: independently ground each E template, recompute successor least R closure, test C, test membership. For PATH, independent productive R replay + all-rule closure scan; exact E delta; final existential goal witness. The raw reference enumerates inference prefixes and E successor states before checking saturated goals, using tuple-set primitives shared with checker; does not use bitmask compiler or normalized BFS. This is algorithmic separation, not independent formal verification or separate trusted implementation. Graph Engine provides structural graph operations later; semantic layer determines relation, scope, inference, constraints and reachability authority. Audit Engine consumer needs correct instance binding, evidence snapshot and action policy; Supervisor semantic knowledge not automatically complete.

## 6. LS9 — assumptions and limitations

12 retained named fixture families; 14 atoms, D two, ≤6 R/E templates combined; no fresh individuals. Goal conjunctive existential, ordered slots; constraint extension variables quantify existing inventory only. All 64 unary seed subsets × six R profiles × five C profiles × four E profiles, 7,680 configurations, ground C(a) goal. Additional cases use binary tuple subsets, repeated vars, existential goal/constraint binding, zero-step and empty negative pattern, 2-step path, grouped/split constraint boundary, strict inductive cover, six independent ground actions. Total 8,361 generated/checked certificates; 7,680 main configurations plus 681 targeted cases. Counts dependent, not independent samples. No exhaustive enumeration of all rule systems, domains, 14-atom initial states or arbitrary receipt strings. Shared schema, tuple-set reference/checker primitives, trusted finite model profile and digest function. Source SG-R07 screenshot unavailable, no full complexity reductions, generic core, proof of program correctness, actual backend, total resource accounting or symbolic invariant search. SG-R05 remains separately deferred. Chosen additions: explicit covers, SHA256 exact input pin, byte/tick budgets, strict JSON profile; research only. Not a complete engineering admission policy.

## 7. Executed experiments

Files `SG05_P3_certificates.py`, `SG05_P3_results.json`. Python standard library. Run `python SG05_P3_certificates.py SG05_P3_results.json`. Two runs byte-identical. P2 regression independently run in disposable directory, P2 bytes identical and P1 count confirmed; no modification to archived P1/P2. P3 checks 25,158, cumulative SG05 2,229+38,519+25,158=65,906 (count each pass once). No SG-R05 counts included.

| Family | Checks |
|---|---:|
| F01 ordered relations | 48 |
| F02 shared binding | 192 |
| F03 repeated variables | 48 |
| F04 malformed inputs | 5 |
| F05 grouped heads | 195 |
| F06 closure | 192 |
| F07 closure/constraint diagnostics | 192 |
| F08 receipts/budgets | 79 |
| F09 quantified obligations | 768 |
| F10 negative constraints | 195 |
| F11 restoration | 192 |
| F12 evolution | 23,052 |
| Total | 25,158 |

Main 7,680 configs: reachable 3,128; unreachable 1,384; initial inconsistent 3,168. All generated verdicts match raw reference and deterministic repeated verification. All cases 3,512 reachable, 1,473 unreachable, 3,376 initial inconsistent (8,361 total). Largest cover 64; longest positive path 2; maximum measured checker ticks 513 (not elapsed time). 39 named receipt or problem mutations rejected: wrong hash/kind, wrong initial, wrong goal, wrong rule/binding/delta, missing closure, incomplete or duplicate cover, malformed masks, goal/inadmissible/unclosed state, false consistency, spliced/reordered path, partial grouped head, omitted deep successor, changed instance, malformed JSON. Additional 5 malformed problem cases. All proper truncations of work budgets for three recorded receipt types return UNKNOWN_BUDGET; exact work budget accepted, byte cap tested separately. JSON records concrete witnesses including strict cover and grouped/split paths. No proof of verifier soundness via test counts alone.

## 8. Provisional mathematical and OI records

Seven P3 local MF keys, not new canonical IDs. Routes are proposals; canonical comparison after all passes.

| Key | Claim | Proposed routes |
|---|---|---|
| SG05-P3-MF01 | Exact closure receipt: derivable and closed iff least closure (within pinned finite profile) | MF-A-0041,0042,0135 |
| SG05-P3-MF02 | Complete grouped evolution path and goal binding certificate | MF-A-0092,0094,0122,0135 |
| SG05-P3-MF03 | Initial-state inclusion, successor closure and goal exclusion iff explicit finite nonreachability cover exists | MF-A-0025,0036,0092,0129,0135; candidate specialized proposition |
| SG05-P3-MF04 | Goal-free inductive overapproximation vs exact reachable set; proof-language scope | MF-A-0036,0129,0135; refine MF03 |
| SG05-P3-MF05 | Pinned instance and initial consistency; distinct rejection/unknown/outcome authority | MF-A-0032,0036,0062,0135 |
| SG05-P3-MF06 | Short additive paths versus exponential explicit cover size; not all certificate-language lower bound | MF-A-0025,0117,0123 |
| SG05-P3-MF07 | Raw RE versus saturated reachability correspondence and independent coverage check | MF-A-0042,0092,0123,0124; P2-MF05 |

21-key intake plan (no canonical promotion): P1-MF01 → grouped binding and MF-A-0015/0019/0122; P1-MF02 → fixed closure MF-A-0002/0039–0043/0123; P1-MF03 → P3-MF01/0135; P1-MF04 → 0124; P1-MF05 → P2-MF02/06; P1-MF06 → P2-MF04; P1-MF07 → P2-MF07/P3-MF06. P2-MF01 → closure invariance/0041/0042; P2-MF02 → restoration at least closure/0123/0124; P2-MF03 → diagnostic closure comparison (no assertion authority); P2-MF04 → grouped vs split and boundary; P2-MF05 → P3-MF07 normalized reachability; P2-MF06 → additive negative persistence + P3-MF01; P2-MF07 → P3-MF06,0025/0036. P3 keys above. These groupings guide next canonical reconciliation; not claim 21 distinct discoveries or independent qualification. No canonical record changes in this pass.

| Key | Residual and research route |
|---|---|
| SG05-P3-OI01 | SG-R07 figure/raw collation, full complexity reductions; MRB-010 |
| SG05-P3-OI02 | Typed/generic/core source profile and actual translation; MRB-010, CRB-002/004 |
| SG05-P3-OI03 | Independent serialized checker and mechanized proof, digest authority, incomplete extraction; MRB-010, OI-09/13/14 |
| SG05-P3-OI04 | Symbolic invariant language, compression and checking, arbitrary existential rules; MRB-001/005/010 |
| SG05-P3-OI05 | History/cost/nonmonotone paths, grouped authorization and actual remediation policy; CRB-007, MRB-010, OI-05/07/15 |
| SG05-P3-OI06 | Complete resource policy, generator cutoff, decoder/grounding/memory/time; MRB-001/005/010, OI-02/03/06/08/11 |
| SG05-P3-OI07 | All 21 MF and 21 OI reconciliation plus actual engine source/consumer census; MRB-010, CRB-002/004/007 |

P1/P2 local OIs remain source-traceable; P1-OI03/P2-OI03 substantially advanced by explicit receipts but independent actual checker/coverage still open. P1-OI05/P2-OI05 advanced for fixed grouped transitions, not history/cost. Source access, generic cores, general expansion, resource governance and canonical integration unresolved. No official OI changes. Three-pass SG05 examination complete within scoped finite research; canonical integration and independent qualification pending. SG06 not initiated.
