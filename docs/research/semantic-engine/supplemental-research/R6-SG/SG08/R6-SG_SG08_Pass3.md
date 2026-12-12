# R6-SG — SG08 Pass 3: adversarial admission and correspondence review

2026-12-12 | ACCEPTED_WITHIN_SCOPE (research only), independent qualification PENDING. Owner expressly requested exceptional third pass, superseding SG08-specific two-round ceiling only. P2 baseline 97c5272155a4cb874f6012e510cc96a68cd1e7ce; current parent 65d2db2c0e6397bf81a161d3ae81306c118aa45c differs only in Graphify outputs, verified by comparison. No new core source lineage, principal family, comparative fixture family or executable rewrite template. Research main only; engineering stage1 unchanged. No QF/S00/Approach B/Supervisor activation.

## 1. Examination manifest

Reopened exact SGFS-v0.1.md (92c66848cbca09d7a2ab46381e047e6b13525c64), P2 reconciliation (2ab6928a2e7d6ac2494465219ff22ca79d311174), P2 report (7510eca3981389810ec91e698f753d441b72d59e), comparative JS (d8c1049398298fbafde2d680c23ab3e44576e789), bindings JS (a0931a3ff3a4dfb7c13072bfc1d8c8ecb0911170), S12 proposal (fa5c1af2931b370a71433d1fa576283b14d3ff3e) and selected full MF-A-0044/0062/0094/0135/0158/0168/0169 records in register (41ca05c7a142d17480a1e364ac36058201551842). Current register has 169 unique IDs, all earlier dispositions retained. Review targets SG08 synthesis, not another full examination of every core PDF. Prior source limitations and P1/P2 counts historical, not freshly replayed. First review exact document and code, then reproduce selected boundary behavior and finite comparison, then ScholarGPT and selected external source verification.

## 2. Seven confirmed boundary counterexamples

These falsify the use of selected P2 research functions as general admission boundaries, not their originally generated-input results or restricted mathematical propositions. Old functions transcribed with equivalent acceptance predicates for tested JSON-like input; lexical sort changed from localeCompare and exception wording changed. No claim byte-identical complete P2 replay.

| ID/family | Prior function and adversarial input | Old behavior | Strengthened reference |
|---|---|---|---|
| P3-B01 F03 | bindings checkWitness: host [[e,A,0,1,o]], query A(x,y), x=0,y=1, ids string "e" | true, string indexing/length | reject nonarray witness; valid ["e"] accepted |
| B02 F03 | same host plus [e,B,0,1,o2], repeated record ID e | true with matching A row | reject duplicate IDs before witness |
| B03 F04 | comparative valid: bind=["x"], atoms=["Px"], cuts=[] | no throw (string mimics atom row) | reject nonarray atom; exact object fields and binder visibility |
| B04 F07 | bindings cover: request snapshot="" with matching receipt and states=[[]] | true (empty string iterable) | reject nonarray initial state; legitimate [] accepted |
| B05 F10 | bindings verify: replace matched edge ID fresh0 by B with same allocated ID fresh0 | true | require fresh IDs disjoint from pre-state |
| B06 F10 | host e, external ledger has e and previously allocated fresh0; replace e with fresh0 | true (ledger not examined) | reject historical reuse, exact ledger binding |
| B07 F10 | request and receipt both version unknown | true (only version equality) | supported version checked independently |

F11 previous consume function accepts YES from a decision string without a verified-witness parameter. This is a prevalidated-caller interface limitation, not evidence of failure of a caller that actually satisfies that precondition. Strengthened toy consumer separates admission, witness, negative proof, coverage, grounding, authority, result type; refuses all enumeration requests rather than misrepresenting witness-only answer as enumeration. No general JS/wire parser, prototype/accessor or malicious-runtime safety, cryptographic trust, external ledger authenticity, actual resource controls or production adapter. Request equality does not imply request admission.

## 3. Mathematical findings and proposed corrections

### 3.1 Reachability rule schema versus derivation identity

MF-A-0044 uses EDGE(x,y)→REACH(x,y) and REACH(x,y)∧REACH(y,z)→REACH(x,z) (RR). P2 S12 uses base plus REACH(x,y)∧EDGE(y,z)→REACH(x,z) (RE). For fixed finite directed E, same typed domain, exact base, no other rule and no reflexive seed, both least closures equal positive transitive closure E⁺. Soundness by derivation induction (base is an edge; composition concatenates nonempty walks). Completeness by induction on nonempty walk length: derive prefix and extend with last edge (also derived REACH for RR). But proof inventories differ: on analytical chain 0→1→2→3 derive Reach(1,3), then combine Reach(0,1) and Reach(1,3) via RR; no Edge(1,3), so that step is not RE, though RE can derive same endpoint by other steps. F01/F06 compare both schemes on same two-node host census with direct one/two-edge oracle, checked local trace and closedness. F12 is only a rule-symbol discriminator; no four-node execution or general proof from counts. Choose RR as canonical proposed S12 receipt inventory, exactly matching 0044; RE alternative only with separately checked rule inventory and endpoint correspondence or verified trace translation. No silent proof substitution. This is a proposal, not freeze. Finite n vertices imply ≤n² endpoint pairs; shortest nonempty walk length ≤n (≤n−1 distinct endpoints); infinitely many walks possible if a cycle lies on a source-target walk. Do not equate complete existence with complete enumeration of all walks. Reuse 0002/0040–0044/0060/0062, no new candidate.

### 3.2 Structural DPO and historical identity

Given sorted injective inclusion presentation K⊆L,C with compatible incidence/labels and exact overlap K, union L∪C with inclusions satisfies pushout universal property: compatible cocone maps agree on K and define unique union map, which preserves incidence/labels componentwise, uniqueness by joint coverage. Same for right C,R. Value-row intersection alone does not establish identity if same ID labels different rows. Require valid maps and collision-free fresh allocation in declared ID lane; for persistent history require Fresh∩U_history=∅, U_history contains live keys, supplied complete and trusted. Track partial identity on unchanged context. P3-B05 proves historical/storage reuse weakness outside P2 assumptions, not refutation of DPO up to renaming/isomorphism. MF-A-0169 already assumes coordinated fresh allocation; retain PENDING. Different explicitly versioned ID reuse model is a different profile requiring new contract. No generic morphism enumeration, arbitrary guard, nonmonic match, history certification or production mutation. Reuse 0157/0158/0168/0169/0135/0062.

### 3.3 Negative coverage, admission and authority

In fixed transition system (S,→), I⊆A⊆S, post(A)⊆A and A∩Goal=∅ imply no admitted finite goal path by induction. Receipt equality does not establish I⊆S or that →/Goal are admitted/defined. Validate request grammar and inventory before coverage. Exact finite path absence: checked derivation + closedness + absent target in complete admitted graph, not negative source fact unless extraction completeness and license. Invalid/rejected witness is not negative answer. Verified positive with incomplete enumeration may answer existence only under grounding/authority; NO with incomplete coverage is HOLD; contradictory verified proofs for same classical obligation imply HOLD/conflict. Evidence support signs distinct from proof verdict. Reference flags stand for independently validated receipts/authority, not accepted caller assertions. F11 truth-table oracle encodes same decision policy, not independently verified evidence producers. Reuse 0094/0042/0025/0028/0038/0014/0102.

## 4. Executed finite evidence

[Script](SG08_P3_adversarial.js) blob b773234c7c145c7778b15d8c298261f52856d0dc; [results](SG08_P3_results.json) blob c9672c6533c178f9a6a5620dab195a25a3b834a8. Executed twice in same tool environment, identical serialized output; no separate Node replay. Replay node SG08_P3_adversarial.js. Same 256 subsets of eight A/B directed slots plus parallel-pair host, two original vertices and possible one fresh; same four templates (replace/delete_source/extend/subdivide), nonloop A-edge match census. Eight existing named families exercised, F02/F05/F08/F09 not rerun. No new family/templates, runtime or memory governance.

| Family | Checks | Scope |
|---|---:|---|
| F01 | 1862 | RR/RE endpoint agreement, positive walk witnesses, independent direct finite oracle |
| F03 | 5 | previous invalid witness/request accept, refusals and valid positive |
| F04 | 4 | malformed string accepted by prior validator (nonthrow), refusal/valid controls |
| F06 | 257 | both rule-local saturation receipts checked per host |
| F07 | 455 | checked no-target closure cases and malformed snapshot/cover controls |
| F10 | 7536 | 1032 matches ×2, 5466 mutations, six paired B05–07 controls |
| F11 | 577 | 576 flag combinations and one old consumer behavior |
| F12 | 1 | rule-symbol discriminator only |
| Total | 10697 | dependent assertions |

F10: 782 admitted, 250 refused; 782×6=4692 altered receipt controls plus 774 historical freshness mutations on fresh-allocating cases =5466; 2064+5466+6=7536. These are correlated checks, not independent samples. P3 stronger verifier wraps existing square checker with admission gates, not independent universal proof kernel. Prior P1 8444 + P2 19810 + P3 10697 =38951 reported dependent assertions, not double-counting repeat runs. All seven boundary cases reproduced and rejected by added controls. No general parser, generic DPO or path backend, actual source/ledger trust.

## 5. ScholarGPT deeper examination and external corroboration

All six same DOI lookups returned OpenAlex metadata and reconstructed abstracts: Goguen–Burstall (1992) 10.1145/147508.147524 W2010883554; Chandra–Merlin (1977) 10.1145/800105.803397 W1979514837; Söldner–Plump (2024) 10.46298/lmcs-20(4:3)2024 W4403214586; Habel–Pennemann (2009) 10.1017/S0960129508007202 W2079370090; Plump (1999) 10.1142/9789812815149_0001 W2154286698; Baget–Mugnier (2002) 10.1613/jair.918 W1887871432. No new mandatory lineage or full proof review. Targeted published Söldner–Plump PDF https://lmcs.episciences.org/14420/pdf printed 3:25–3:26 Thm3.8, 3:26–3:27 Thm3.9 (text verified): commuting injective maps, reduced chain condition and joint surjectivity imply pushout; uniqueness up to isomorphism under hypotheses, not history. University published-version mirror https://eprints.whiterose.ac.uk/id/eprint/218207/ ; publisher and mirror screenshot attempts failed, so textual verification only. Habel–Pennemann publisher abstract https://doi.org/10.1017/S0960129508007202 supports explicit conditions and pre/postconditions, not implemented compiler. No Isabelle execution or full core-source PDF collation; earlier SG-R08 report/final edition issue remains.

LS2 Critical inquiry: request binding ≠ admissibility; equal endpoint closure ≠ derivation identity; pushout iso ≠ persistent history; valid witness ≠ authority; finite endpoint relation ≠ finite walk enumeration. Seven counterexamples directly challenge previous checker boundary assumptions, not source theorem.

LS4 Key concept clarity: identity vs row equality vs iso; context freshness vs pre-state/history freshness; supported version vs equal version string; grammar vs interpretation; statement/derivation/receipt; positive closure vs reflexive star vs walk enumeration; coverage vs admission vs source grounding. Institutions satisfaction under notation change, not codec-level equality; CQ equivalence/minimality not occurrence or proof identity; Plump sharing preserves distinctions in rewrite semantics.

LS5 Structure mapping: independently admitted request → exact grammar/profile → trusted source/snapshot/scope/inventory → producer → independently validated witness/proof and coverage → grounding/authority → consumer. Historical allocation separate lane outside graph pushout. S12 RR, role-aware B proposed view, A optional, C conditional; no universal winner. Keep all eight SGFS sections, append P3 clarification.

LS8 Fact check: exact prior code/record locators checked; seven boundary behaviors reproduced; 257 hosts, 1032 matches, 782/250 and 5466 mutations, 10697 assertions, 576 flags, F12 limited. Source theorem supports structural square assumptions not history, screenshot failure disclosed. Baget–Mugnier restricted rules/constraints do not justify arbitrary finite search completeness. No independent proof or production backend. RR/RE equality proven at endpoint scope, traces differ; all earlier record dispositions unchanged.

LS9 Assumptions: exact JSON-like shapes and types, finite complete named inventories, nonempty domain, ordered roles/unique IDs, trusted external snapshot/profile/ledger/authority; same typed E, no extra rule or reflexive seed; monic typed exact-image DPO, disjoint fresh allocations and immutable compatible metadata; complete guarded successor relation for negative coverage, not source-wide completeness; C unique binder IDs and visibility. Budgets, parser, cryptographic trust and adapter/source correspondence not established.

## 6. Reuse, research OI and stop

No new MF ID; reuse 0015/0062 (B01/02), 0131/0136/0135 (B03), 0094/0042/0025 (B04), 0157/0158/0168/0169/0062/0135 (B05–07), 0044/0040/0041/0042/0060 (RR/RE), 0014/0025/0028/0038/0102 (consumer). Preserve 169 PENDING and 452 historical groups unchanged. Route MRB-010/CRB-002/004/OI-09/13/14 request/receipt/schema/actual adapter; MRB-001/005/010/OI-02/03/06/08/11 exact inventory, coverage and budget; CRB-007/OI-05/07/15 DPO freshness/guard/history; MRB-010 source/edition/mechanized qualification. Retain prior seven OI routes and SG03/SG06 residuals; no official OI change. S12 25/24 membership unchanged; RR clarification only, 0013 conditional on expression mapping, 0016 optional A view. No freeze. SGFS v0.1 clarification and reconciliation submitted for owner review. Exceptional third pass complete; no further pass, QF/S00/Approach B or engineering authorization inferred.
