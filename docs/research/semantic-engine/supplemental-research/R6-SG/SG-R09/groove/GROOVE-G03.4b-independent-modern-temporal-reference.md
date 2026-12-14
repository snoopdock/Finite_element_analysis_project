# G03.4b — Independent modern mathematical temporal reference

2026-12-14 | Supplemental GROOVE research on main; MDP-HOLD-001 unchanged. Disposition PASS_SCOPED_MODERN_TEMPORAL_REFERENCE. Complete G03.4b on the frozen modern relation and formula contract; no native temporal execution, native verdict or production solver admission.

## 1. Exact input and reproducibility boundary

[G03.4a temporal contract](g034a-temporal-contract.json) blob 277b6d43dc660fb46e1abfe83c5d3b787f5fc392, read at ff883d968d4b05ff848c4cf6d28c2ade496fa87d. Reopened all six baseline input files and checked reported Git blob pins against contract: states f4d9b4a7326cc3d37a65a855233656d8bd11fa90; actions 91f74937e9d296bde24142bdc0868f638d967ad7; support c68692a4c9edaa78fb8644dd4d9c984a67f51817; properties 930ff557f5e2dbb4035be7659214ddf70f14e634; completion 7d362ef862ce3152d97277021307be348a9f6919; historical contract 7f8df272b92968d193741980376c969277aab207. No historical or frozen modern input edits. G03.3.4 previously verified exact native core correspondence; this is reference computation using the frozen mathematical files, not reexecution of the qualified native artifact. Initial 1234|0|0000, 1081 states.

Recomputed support from 3816 concrete occurrence rows, checked endpoint and action identity, Q from state keys, completion at raw deadlock domains, all four profile adjacency counts and reachability. Preserve labelled and concrete occurrences for witnesses; deduplicate successor state pairs for state CTL/LTL. A_RAW 3804 labelled/3804 pairs, 33 deadlocks; N_RAW 5394/4847, 1; T 3837/3837, 0; N_TOTAL 5395/4848, 0. All reachable. Artificial completion distinguished from Q and A. Use exact frozen maximal-path raw CTL and infinite-path total CTL/LTL semantics; AU requires nondead before universal predecessor step.

## 2. Methods and executable evidence

[Reference engine](g034b-reference.js) blob 78123054483fe34b08782d0012431736c05b5bb4 executes global round-wise least fixed points for EU/AU and dual EG, compared to a reverse worklist with distinct-successor counters and an independently structured greatest-fixed-point EG. Shared Boolean/atom and immediate predecessor functions; not two completely isolated implementations. Compare exact sets, not counts. All 56 CTL sets pass. [Certificates](g034b-reference-certificates.json) blob ba155ce4f592ae75b1a167a000091401002002be contains sorted 1081 state keys; each set consists of zero-based inclusive index intervals. 13 distinct CTL sets; 127 interned sets in total including SCCs (not 127 different CTL results). [Summary](g034b-reference-summary.json) blob 2f957c022c29b332b880dbac98f1a9df37bf9b93. 32 primary CTL plus 24 diagnostic sets, 12 ordinary LTL plus 4 fair LTL initial cells. Twelve paired Boolean controls recompute standard truth tables and reconcile stored source predictions, not native parser or safe expression evaluation.

For ordinary LTL, search reachable bad states for G invariants, leader-to-nonleader paths for persistence, violating next-edge occurrences for next-message condition, and induced leader-free cyclic SCCs for F/GF counterexamples. Independent check via CTL equivalences for exact universally quantified state-LTL fragment on total profiles: G !U -> AG !U; F H -> AF H; GF H -> AG AF H; G(!H | G H) -> AG(!H | AG H); G(!H | M | X M) -> AG(!H | M | AX M); G !D -> AG !D. These are not claimed as a generic LTL-to-CTL translation. For positive cells, complete scoped graph search and equivalent CTL set agreement; negative cells have explicit prefix/nonempty closed cycle, each edge matched to exact source/rule/binding/target/origin occurrence. Independently evaluate actual LTL AST over ultimately periodic word with cyclic next/F least/G greatest fixed points, not merely a presumed violation. All 12 false LTL cells have checked counterexamples. Four true ordinary LTL cells have graph certificates (absence of twoLeaders, no leader loss). No native lasso claim.

Ten in-memory corruption controls reject missing/duplicate CTL cells, wrong set/initial verdict, missing lasso, empty cycle, fabricated occurrence, corrupted fair justice, changed fair verdict and premature native Boolean verdict. Same source generator checks certificate; not an adversarial hardened generic certificate parser. Separate [fair SCC readback implementation](g034b-fair-scc-crosscheck.js) blob ed578fb606cf0e83d21a5099b947d0e14b3173d0 and [result](g034b-fair-scc-crosscheck.json) blob 5ccd8a8bf728c2302680fef6a262a8015a781013 verify exact component memberships and justice flags by per-state forward/mutual reachability instead of Kosaraju, plus explicit prefix/cycle membership and justice rechecks. Both computation functions executed in V8 and then preserved verbatim via function source. Node standard-library CLI wrappers hash full input bytes with Git blob SHA1; wrappers not separately executed in this turn. Input identity for V8 based on repository-reported pins. Readback checked exact stored summary/certificate CTL, LTL and Boolean arrays and all file identities. No new manual workflow required.

Reproduce from directory with pinned inputs: node g034b-reference.js > local-reference.json ; node g034b-fair-scc-crosscheck.js > local-fair-crosscheck.json. First emits summary and certificate in one JSON; compare separately with stored files as parsed objects, not raw byte formatting. Second reopens exact certificate and summary pins.

## 3. Full CTL set cardinalities

Initial verdict in parentheses; all four profiles share initial truth values for each primary formula, yet not all full sets.

| ID | Formula | A_RAW | N_RAW | T | N_TOTAL | Initial |
|---|---|---:|---:|---:|---:|---|
| CTL-01 | AG !twoLeaders | 1081 | 1081 | 1081 | 1081 | true |
| CTL-02 | AG EF hasLeader | 988 | 988 | 988 | 988 | false |
| CTL-03 | AF hasLeader | 544 | 540 | 544 | 540 | false |
| CTL-04 | EG !hasLeader | 537 | 541 | 537 | 541 | true |
| CTL-05 | AG (!hasLeader or AG hasLeader) | 1081 | 1081 | 1081 | 1081 | true |
| CTL-06 | AG (!hasLeader or hasMsg or AX hasMsg) | 788 | 704 | 788 | 704 | false |
| CTL-07 | EF transformerDeadlock | 1081 | 1081 | 1081 | 1081 | true |
| CTL-08 | AG !nativeDeadlock | 988 | 988 | 988 | 988 | false |

Exact formula strings are in the pinned manifest; table uses 'or' for readable disjunction, not different native syntax. Derived deadlock atoms remain reference-only.

Deadlock probes:

| ID | Formula | A_RAW | N_RAW | T | N_TOTAL | Initial |
|---|---|---:|---:|---:|---:|---|
| DX-01 | AX true | 1081 | 1081 | 1081 | 1081 | true |
| DX-02 | AX false | 33 | 1 | 0 | 0 | false |
| DX-03 | EX true | 1048 | 1080 | 1081 | 1081 | true |
| DX-04 | EX false | 0 | 0 | 0 | 0 | false |
| DX-05 | AF false | 0 | 0 | 0 | 0 | false |
| DX-06 | EG true | 1081 | 1081 | 1081 | 1081 | true |

Raw and totalized versions happen to agree exactly on primary sets; probes DX-02/03 separate them. This is scoped evidence, not universal totalization invariance. Initial-only probes also fail to separate all profiles. Full sets mandatory.

## 4. Ordinary and fair LTL

| ID | T | N_TOTAL | WF1_CLASS_T | WF1_CLASS_N_TOTAL |
|---|---|---|---|---|
| LTL-01 G !twoLeaders | true | true | — | — |
| LTL-02 F hasLeader | false | false | false | false |
| LTL-03 GF hasLeader | false | false | false | false |
| LTL-04 G (!hasLeader or G hasLeader) | true | true | — | — |
| LTL-05 G (!hasLeader or hasMsg or X hasMsg) | false | false | — | — |
| LTL-06 G !transformerDeadlock | false | false | — | — |

Ordinary F/GF negative witnesses use four-edge message-2 cycle at initial in both profiles. Deadlock-free negative uses four deletion prefix and one completion. Next-message T witness prefix 10, cycle 1: five-step initial election, actual follower deletion at 1234|1|0000 -> 134|1|0000 violates the next-message condition, then further progress to completed deadlock 14|1|4004. N_TOTAL witness prefix 6 and property loop at 134|1|0000. Both include actual violating step. Derived completion edges not claimed as actual GROOVE transitions.

Fair classes from G03.4a enabled state counts create1 75, forward1_at1 74, forward1_at2 86, forward1_at3 94, elect1_at4 62. Justice class a requires GF !enabled(a) or GF taken(a). Over a cyclic induced SCC, each obligation must have some state with class disabled or some internal matching actual occurrence; strong connectivity permits a recurrent walk visiting each required witness. If an infinite recurrent subcomponent satisfies all justice predicates, its containing maximal SCC does as well (existential justice witnesses preserved by inclusion). Count cyclic leader-free SCCs: T 111, 65 justice-accepting, 46 rejecting; N_TOTAL 115, 69 accepting, 46 rejecting. All 541 leader-free states reachable by leader-free prefixes (irreversible H and globally reachable carrier); algorithm also checks reachability explicitly for F/GF search. Two independent SCC decompositions agree exactly on all component sets and justice flags. Fair nonvacuity also established by an elected fair path (T prefix 12, completion at 4|1|4444; N_TOTAL prefix 11, hasLeader loop at 4|1|4440). Both fair overlays are nonempty and contain election and non-election paths.

Decisive fair non-election witness in both total profiles:
1234|0|0000 --del-proc(1,2,3)--> 134|0|0000 --del-proc(1,3,4)--> 14|0|0000 --del-proc(1,4,1)--> 1|0|0000 --del-proc(1,1,1)--> -|0|0000, then repeat corresponding explicit completion. All five class predicates disabled throughout recurrent cycle, none taken, every justice obligation satisfied. H false along entire lasso. Thus fairness does not restore eventual or recurrent election. No fairness assumed over deletions; no claim for other fairness contracts, native fairness, arbitrary LTL or strong fairness.

## 5. Research-local interpretation and historical delta

G03.4b-L01 (VERIFIED_REFERENCE_POSSIBILITY_LOSS): additional per-state forward reachability computed from actual frozen transformer actions finds exactly one state with no path to a leader, -|0|0000; exactly 93 states can reach it. Independent set equality with CTL-02 complement. CTL-02 and CTL-08 both have 988 satisfying states. Historical CTL-02 true everywhere on 240-state carrier; modern initial false. This is changed reachable model, not demonstrated native checker bug.

G03.4b-L02 (VERIFIED_REFERENCE_OBSERVATION_DIVERGENCE): four extra inevitable-election states under transformer progression, exactly 1|0|1000, 2|0|0200, 3|0|0030, 4|0|0004. Native observation loops permit indefinite postponement while transformer-only progression must eventually elect there. CTL-03/04 differ by four states, CTL-06 by 84. Full set comparison, not initial-only verdict.

G03.4b-L03 (VERIFIED_REFERENCE_NEXT_MESSAGE_FAILURE): six actual follower-deletion occurrences connect elected empty-message configurations to elected empty-message configurations: 1234->134, 1234->124, 123->13, 124->14, 134->14, 234->24 (each elected, owners 0000). N_TOTAL adds 15 hasLeader observation loops on elected message-free states, giving 21 violating occurrence edges. All six true transformer violations have no messages and preserve H. Historical T CTL-06/LTL-05 true, modern false. Do not attribute this delta solely to property-loop inclusion.

G03.4b-L04 (VERIFIED_REFERENCE_FAIR_LIVENESS_FAILURE): all four fair cells false via the explicit empty-carrier fair lasso, plus exact SCC evidence above. Historical fair cells true on fixed historical carrier; modern class interpretation explicitly scoped in contract. A scheduler fairness obligation cannot compensate for deletion of the subject of the obligation.

These are research-local findings and reference evidence, not new official MDP OI allocations or native defect findings. Historical graph and qualification unchanged. The full exact readback confirms 56 CTL sets, 16 LTL cells, 12 negative witnesses, 13 distinct CTL sets, 127 total interned sets. Source predictions of two raw equivalence mismatches remain native-pending; no false conformance claim for Boolean safe forms.

## 6. Next gate

G03.4c: requalify exact original grammar/binary/runtime and complete closed GTS; compare actual modern CTLMarker native sets on A_RAW and explicitly totalized T facade separately (six primary plus six probes per route), atomic valuation and successor role/closure evidence, raw 12 and safe 12 Boolean cases with AST and results, CLI route discriminators as separate diagnostics. Treat source-level equivalence prediction as falsifiable. No native N profile promotion or derived-atom qualification absent new contract. Native LTL in G03.4d, with explicit native product/guard/closure and lasso handling, null-completion and equality/hash/storage controls. No new formula denominator, timeout inflation, stage1 or production changes. MDP remains suspended.

## Frozen implementation/result pins

- g034b-reference.js 78123054483fe34b08782d0012431736c05b5bb4
- g034b-reference-summary.json 2f957c022c29b332b880dbac98f1a9df37bf9b93
- g034b-reference-certificates.json ba155ce4f592ae75b1a167a000091401002002be
- g034b-fair-scc-crosscheck.js ed578fb606cf0e83d21a5099b947d0e14b3173d0
- g034b-fair-scc-crosscheck.json 5ccd8a8bf728c2302680fef6a262a8015a781013
