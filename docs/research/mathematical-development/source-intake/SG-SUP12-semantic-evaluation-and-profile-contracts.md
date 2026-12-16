# SUP12 synthesis B — Semantic evaluation and partial satisfaction contracts

2026-12-16. Owner explicitly requires clear responsibilities, nonduplication and computational boundaries. Provisional normative proposals for later mathematical qualification, not accepted architecture, code or official OI disposition. See [preservation](SG-SUP12-contextual-preservation-framework.md), [dossier](SG-SUP12-mathematical-foundation-dossier.md), [Fritsche review](SG-SUP12-Fritsche-2026-weakest-application-conditions.md). Main research only; MDP and GROOVE hold retained. Align with project Notes 001–006, SGFS v0.1 (research), OI-10 authority hold, no backend selection by speed.

## 1. Semantics, coverage, authority

Semantic profile S describes graph carrier/types, match class incl. edge identities, condition grammar, quantifier scopes, object vs match evaluation, interpretation of ground atoms and external solver obligations, truth/evidence rules, resource and authority profile. Input request pins (immutable source/graph digest, extraction/schema version and coverage, constraint ID/version/AST, base binding or closed mode, profile/solver version, assumptions, requested observation, budget). Validate all input and domain, otherwise INVALID_REQUEST (request failure distinct from truth or unsupported). Graph extraction incomplete is not a verified empty graph. Closed-world absence only under certified completeness for the relevant query incl. negative/global dependencies; open world or unsupported extraction does not assume false. Scientific semantic claims require validated interpretation/solver evidence beyond graph structure. Reuse earlier six identity lanes rather than invent new canonical identifiers.

For complete admitted finite graph and finite nested condition, semantic evaluation returns SAT or VIOLATED if proof/counterexample sufficient; not required to enumerate all witnesses when a decisive certificate exists. For partial evidence let K nonempty set of admissible completions under declared assumptions. Sound SAT if all K satisfy, VIOLATED if all K falsify. UNKNOWN if not established; may occur even when one truth value holds in all completions (bounded or incomplete method). If K empty/conflicting evidence, return CONFLICT/INVALID_EVIDENCE as operational hold, not vacuous SAT and VIOLATED. UNSUPPORTED means known absent/unqualified requested semantics, not an established negative or a budget timeout. Budget/extraction/solver timeout yields UNKNOWN with reason, unless sufficient valid decisive certificate already present. Explicit cancel and stale status; do not overwrite current results. Four main semantic statuses SAT/VIOLATED/UNKNOWN/UNSUPPORTED; request/evidence/stop status orthogonal. No four-valued logic implied; separate proof system if someday chosen. Three-valued conservative Boolean composition can short-circuit true disjunction or false conjunction, is sound but not complete for correlated unknown clauses (x OR NOT x can return UNKNOWN unless proof resolves). For quantifiers: known existential good witness suffices; known universal counterexample suffices; existential falsity and universal truth require all extensions ruled out/verified under coverage or proof. No infinite search obligation.

## 2. Two contracts and shared substrate

| Contract | Full semantic evaluation (SE) | Partial satisfaction profile (PSP) |
|---|---|---|
| Question | Truth of whole specified condition at admitted point | Which declared diagnostic obligations are established, missing, unresolved or not computed? |
| Input | Admitted request plus graph/binding/coverage | Same admitted snapshot, semantic evidence refs and diagnostic metric policy (scope, coverage, budget) |
| Authority | Verdict within declared formalism only | Read-only diagnostic; no verdict override, no repair/commit authority |
| Output | status, reason, exactness/proof mode, evidence/witness/counterexample, coverage/dependency receipts, assumptions, immutable provenance, work counters | profile version, context, anchored obligation keys, satisfied/violated/unknown/not-evaluated/unsupported per queried item, prefix values, optional deficit/count values or intervals + units and multiplicity, exact/partial/bounded/unknown flag, coverage denominator known or unknown, proof references, added-work counters, truncation reasons |
| Work | Perform sufficient sound evaluation; may short circuit, incremental or complete recompute | Reuse shared evaluated truth; request additional calculations only for declared diagnostic need and budget |
| Stop | decisive certificate, resource stop, unsupported, stale/invalid | requested coverage satisfied or explicit limit; report omitted obligations, never zero-fill |
| Forbidden | policy approval, fabricate source facts, infer scientific validity from shape | independent duplicate semantic engine by default, alter evidence, treat score as truth, conflate missing/unexamined, rank/execute by itself |

SE is complete evaluation of the condition, not exhaustive enumeration, not full recomputation, not global validation of every repository property. Isolated independent replay used when justified for verification; deliberate redundancy documented. PSP is generally optional: if SE evidence contains all requested diagnostics, projection should trigger zero new primitive evaluation calls. If SE short circuits, PSP may ask same shared evaluator for missing anchored evidence. Do not promise zero extra work for richer profiles. PSP may compute logic/aggregation over returned evidence but may not implement competing truth semantics; measure requests/dedup and why extra work required. Soundness of output follows only from semantic/profile coverage/representation proofs, not a modular architecture diagram. Neither selects a library.

Proposed shared semantic substrate (logical responsibilities, not module count): typed match enumeration/existence with edge identities, scoped variable binding, domain-solver invocation, Boolean/quantifier composition, memoized evidence and dependency receipts. Cache key includes complete immutable snapshot plus profile, bound expression/assignment, extraction/coverage and assumptions, solver version, evaluation mode and operation (existence vs count vs enumeration vs proof). No reusing one witness as all witnesses. Different request budgets may reuse a complete certificate; incomplete result is never cached as complete. Same logical key within a run can coalesce in-flight evaluation; same snapshot/profile result stable under deterministic admitted method, independent of order. Cross-snapshot reuse only with certificate of unaffected dependencies incl. absence, global query, recursive closure, updated attribute and coverage; otherwise invalidate. Atomic publication only if request snapshot still current. Preserve source/target binding and projection type; no inferred occurrence identity from label/hash alone. Work counters and query receipts make deliberate duplicate verification distinguishable from accidental recomputation.

PSP metric examples: fixed premise violating count (Fritsche), fixed active layer and IG(P,Q) deficit (Lauer), selected diagnostic obligation vector. Each specifies language fragment, exact domain, multiplicity, aggregation, units, representation identity, progress/equality policy; exact iff coverage/premises proven. Leaf totals not generally additive under shared subconditions or nested quantifiers. Optional multiple profiles if they measure distinct observations; no arbitrary composite score or automatic scientific severity. For finite known N obligations and k verified failures, u unresolved, failure count lies [k,k+u] when every remaining obligation proven valid, disjoint counting and complete enumeration of N keys; if population unknown, no invented finite upper bound. Empty set metric zero only with verified coverage. Prefix truth may use earlier evaluation evidence but can be different query; do not claim SE automatically computes all prefixes. No inference of global consistency from a bounded profile or from partial witnesses. For a profile that exactly enumerates all canonical outer failures, zero implies SAT only with certified theorem and admitted domain; authority remains SE.

## 3. Computational boundary and cost accounting

For finite patterns/hosts, naive injective matching enumerates up to falling factorial of host vertices and host edges by pattern sizes, filtered for typing/incidence; more efficient methods possible, no polynomial claim. Intermediate pattern family may reach 2^n-1 for independent features; overlap classes of two n-node same-type isolated patterns reach sum_k C(n,k)^2 k! (10 -> 234662231). Nested shifts and joins may multiply terms/matches; incremental maintenance exchanges recomputation for indexing/memory and invalidation. Repair sequence search branching b and depth d may explore sum_{j=0}^d b^j nodes, no finite search from finite catalogue with unbounded parameters or sequence length. Separate condition evaluation on a fixed finite host from satisfiability/implication over all hosts, unbounded reachability, general termination and complete rule certification. No general decidability promised for latter; sound proof, scoped solver or unknown. Nonmonic/collapse, general recursion, infinite models, attributes, arithmetic, semantic entailment only after matching profile and dedicated proof. Use explicit budgets: wall time, CPU, peak memory, candidate matches/overlaps/materialized conditions/diagnostic obligations, recursion/search depth, proof size, optional solver calls. Exact numerical thresholds TBD by owner and benchmarks; no arbitrary global cutoff. Record actual measured resource counters, stop reason, requested/evaluated domain, cache hits/misses, reused evidence, new evaluations and deliberate verification work. Streaming/lazy/symbolic/counting methods must retain exactness certificate or declare bounded/unknown. No exhaustive PSP prerequisite for truth; no unlimited fallback to full enumeration. Preserve positive and negative contextual dependencies.

## 4. Admission & acceptance criteria (proposed, not executed implementation tests)

| ID | Behavior/structure test | Required result |
|---|---|---|
| SE01 | Verify finite closed graph against independent explicit injective enumeration including parallel edges and same-label vertices | SAT/VIOLATED agreement plus matched binding/edge identities |
| SE02 | Empty complete extension set vs incomplete extraction | universal SAT and existential VIOLATED in former; UNKNOWN where absence not provable in latter |
| SE03 | Shared versus separate witness fixture, nested negation, capture, HP nonempty object versus match mode | same binding throughout, distinguish outcomes, reject mismatched mode |
| SE04 | Identity/disjunction Left typo fixture and replacement witness blocked in host | compiled guards compare actual result; incorrect guard rejected; no shortcut from minimal overlap |
| SE05 | Truth short-circuit (one existential witness / one universal counterexample) | definitive only with valid evidence; no claim complete witness census |
| SE06 | Missing external interpretation or incompatible graph/solver profile | unsupported or unknown with reason; no graph-truth-to-scientific-truth promotion |
| SE07 | Deliberate contradictory evidence, malformed binding, empty completion set | operational hold, not vacuous both SAT and VIOLATED |
| SE08 | Time/memory/cancel before decisive certificate; after adequate verified certificate | unknown or stop with reason in first; definitive only when verified certificate remains admitted in second |
| SE09 | Old snapshot completion arriving after new one, changed coverage/profile | do not overwrite current or reuse stale result |
| SE10 | Incremental positive/negative/global/attribute edit plus retraction, compare independent clean reference | equality of exact values and occurrence identities/provenance; invalidate/rebuild/unknown if unproven |
| PSP01 | SE already evaluated all requested obligations | projection only; zero new primitive calls, identical evidence refs, no independent evaluator |
| PSP02 | SE short-circuits, richer PSP requests unseen alternatives | only required new calls through shared evaluator; explain and count added work |
| PSP03 | Profile budget truncation and unknown population | unknown/partial coverage and count bounds only when justified; never exact zero |
| PSP04 | Fritsche outer wrapping, graph automorphism, parallel-edge identity | truth equivalence not metric equality; declared occurrence semantics and multiplicity |
| PSP05 | Lauer intermediate extension tests and corrected earlier-layer bounds | preserve S inclusion, count strict gains, detect lost prefix and distinct incompatible witnesses |
| PSP06 | Repeat query with same snapshot and profile; modify match scope or absence evidence | reuse only compatible complete receipts, invalidate on scope/coverage change |
| PSP07 | Stress independent extension and overlap combinatorics (analytic + bounded fixtures) | enforce budget, retain exact truth certificate if already known; explicit no unbounded enumeration |
| PSP08 | Same scalar score but changed failing ID, protected deletion, and repair vs impairment | report gross separate events and structural removal; no policy bypass |
| PSP09 | Turn off PSP | SE verdict and evidence identical except optional instrumentation; PSP cannot cause truth change |
| PSP10 | Concurrent request/cancel with shared in-flight cache | no stale publish, no contaminated complete result; bounded reexecution |
| IN01 | Predicted ledger vs detached actual transform; true guard but dangling/inapplicable rule | no application absent gluing; compare exact identities, gross and net when applicable |
| IN02 | Deliberate false predicted delta, conflicting proof, unknown hard obligation | block automatic admission, retain discrepancy and fallback re-evaluate |
| IN03 | Hard constraint broken before; weak strict progress; authorized/unauthorized deletion; temporary soft degradation | distinguish guarantee/preserve, local progress and policy; hard publication gate separate, no arbitrary authority |
| IN04 | Greedy setup trap + neutral cycle | explicit stuck/budget vs solved, allowed temporary soft search only with declared bounds/rank |
| IN05 | Adapter returns image-deduplicated match or ambiguous track | detect mismatch, withhold metric and transition certificate, no backend substitution without correspondence |
| IN06 | Trace shared computation path and independent checker invocation | one logical authority for semantic semantics; deliberate verification isolated and measured; criteria include structure and behavior, not only input/output |

Acceptance thresholds: zero unsound definitive verdicts or incorrect exact counts within each admitted finite test domain; all mandatory negative/unknown cases correctly withheld; structural receipt validation and provenance; PSP no duplicate computation in PSP01 and no truth authority; record performance without selecting universal speed target. Tests are necessary evidence, not proof of general correctness. Implementation, actual adapters, real repository fixtures, resource enforcement and independent oracle qualification remain future gates.

## 5. Partial-evidence bounded check actually executed

Conservative three-valued computation checked against all completions of two independent unknown Boolean facts. Model is not a general solver or proof of graph-extraction adequacy.

```python
from itertools import product
def neg(x): return None if x is None else 1-x
def conj(x,y): return 0 if 0 in (x,y) else 1 if x==y==1 else None
def disj(x,y): return 1 if 1 in (x,y) else 0 if x==y==0 else None
exprs=[lambda a,b:a,lambda a,b:b,lambda a,b:neg(a),conj,disj,
       lambda a,b:disj(a,neg(a)),lambda a,b:conj(a,neg(b)),
       lambda a,b:neg(conj(a,b))]
exact=unknown=avoidable=0
for a,b in product((None,0,1),repeat=2):
    completions=list(product(*[(0,1) if x is None else (x,) for x in (a,b)]))
    for f in exprs:
        out=f(a,b); possible={f(x,y) for x,y in completions}
        if out is not None:
            assert possible=={out};exact+=1
        else:
            unknown+=1;avoidable+=len(possible)==1
assert all([]) and not any([])
assert disj(1,None)==1 and conj(0,None)==0
assert disj(None,neg(None)) is None
assert (exact,unknown,avoidable)==(48,24,3)
```
Observed 72 cases; 48 definitive, 24 unknown, 3 of unknown logically decisive under exhaustive completions but not inferred conservatively. All definitive verdicts agree with completions. No claim implementation tests SE01–IN06 have run; these are specifications requiring future implementation/review.

## 6. Downstream relationship

Prospective transformation analyzer is separate read-only consumer of shared evaluator with rule/match/applicability and predicted gross ledger; exactness needs compiler proof not just endpoint identity. Conflict graph evidence proven absence / potential / demonstrated; no cycles-as-impossibility. Remediation decision applies hard invariants, protection, authority then Note004 quantitative policy. Independent post-execution semantic verifier checks mandatory constraints and ledger on detached actual result; rollback/control is not mathematical inverse. Distinguish source graph, dependency graph, conflict graph and transition graph. Preserve policy and authority boundaries in SUP12 Proposition4 note. No final architecture or software selection.
