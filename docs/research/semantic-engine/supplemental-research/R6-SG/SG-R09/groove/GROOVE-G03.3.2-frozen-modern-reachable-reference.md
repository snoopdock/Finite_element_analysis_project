# G03.3.2 — Frozen modern reachable mathematical reference

2026-12-14 | Separate owner-authorized GROOVE research on main under MDP-HOLD-001. Disposition PASS_CONDITIONAL_REACHABLE_REFERENCE_NOT_NATIVE. G03.3.2 mathematical gate completed; G03.3.3 native exhaustive exploration remains pending. No original grammar, historical result, stage1, production integration or MDP resumption changes.

## 1. Scope and provenance

Exact profile inherited from G03.3.1 (report blob 97ada62bacc776423c44863731975172bbde018f; commit 485954b00e807ff54d2439a8218b2f8ec021474e): original leader-election grammar archive SHA256 a2a1f146c3d689001d96f02acd9fa468658520a2a6ca57e754bd331b3ec5ce71, original start-4, GROOVE 8.0.0 distribution SHA256 faf6e67488dacb7b553c7b2ea49a4d3f02d5cba3617d78de90bd66a9c940b152, SPO-simple, noninjective, strict structural dangling excluding value-target edges, configured default algebra. Pins carried forward, not reacquired in this mathematical gate. G03.2a and G03.2b native evidence remains frozen. Source-derived singleton deletion, self-forward and self-election remain native hypotheses. Do not equate this reference with a new native execution, historical 240-state relation, or G01 conditional 1080 model.

Reopened and pinned the G03.3.1 compact/relational implementation 4f45adac51ec8ad5bb40256bcc80f4dc4e5263b3 and its receipt 92b39996c38fb1eaae464acb5349c6f85a02ddaf. Implemented independent explicit labelled-graph BFS, using graph-row sets and actual next/has/flag incidences to enumerate bindings and execute removals/additions, rather than importing either earlier successor function. Shared source-derived interpretation is intentional; none is a general graph rewriting interpreter. The compact key is used for export/collision detection, not for generation of next topology or candidate rule bindings. Source graph reconstructed from every key and compared exactly, including counter, process flags, next, message carrier and has incidence. Value-node algebra and isolation and native graph/control-state correspondence still need separate tests.

## 2. Mathematical fixed point and certificates

Initial graph key 1234|0|0000. Every key is sorted live IDs (or '-' for empty), election bit and four owner digits in message-ID order. For example 4|0|4000 means singleton follower P4 with self-next holding M1, whose origin P1 is absent. Counter fixed at 4. BFS stores the complete successor occurrence census for every visited graph, plus one actual predecessor edge and shortest discovery distance for each noninitial state. Strictly descending parent ranks to initial establish reachability; every generated successor is in the state census; recomputed action multiset exactly equals persisted census. Thus the least reachable fixed point under the model is exactly the invariant carrier, not merely a closed overapproximation. BFS state cap 50000, action cap 500000 (same reference budgets as G01); frontier remaining zero; no native timeout/heap or workflow changes.

| Live processes | Reachable | Previously derived carrier |
|---:|---:|---:|
| 0 | 1 | 1 |
| 1 | 60 | 60 |
| 2 | 300 | 300 |
| 3 | 480 | 480 |
| 4 | 240 | 240 |
| Total | 1081 | 1081 |

541 states without elected leader, 540 with one. Exact shortest-distance layers 0..15: 1,8,27,54,80,111,128,138,137,123,106,76,52,28,10,2. Maximum shortest distance 15; round-wise fixed point stable after expansion of layer 15. 1080 parent certificates, 1081 closure checks. Independent fixed-point set expansion on G03.3.1 compact full-carrier arcs confirms all states and exact shortest distances.

## 3. Frozen transition and property denominators

| Transformer | Binding occurrences |
|---|---:|
| create-msg | 1108 |
| del-proc | 850 |
| forward | 1208 |
| discard | 501 |
| leader | 149 |
| add-proc / first-proc / discard2 | 0 |
| Total | 3816 |

Initial 8 actions (4 create-msg, 4 del-proc) agree with prior bounded native admission, not a new native observation. A denotes rule-labelled transformer support: 3804 distinct (source,rule,target) triples, also 3804 distinct unlabelled source-target pairs for this reference. 3816 distinct (source,rule,binding,target) occurrences. Distinguish the three denominators even when counts coincide. Support multiplicities: 3794 triples of multiplicity 1, eight of multiplicity 2, two of multiplicity 3. All excess occurrences arise from singleton self-forward (see L04). 34 transformer self-loop occurrences, 22 distinct self-loop support triples, 22 source states. Four singleton deletion bindings and 15 singleton self-election bindings.

33 transformer deadlocks, 32 with leader; sole no-leader deadlock is -|0|0000. Exact shortest four-deletion trace: delete P2 (1,2,3), P3 (1,3,4), P4 (1,4,1), P1 (1,1,1). Last alias still native-pending. An explicit self-forward trace and exact arc retained in summary. Empty carrier has no mathematical path to election, but this is not yet a qualified native temporal result.

| Property | Truth-labelled states | Candidate typed binding count |
|---|---:|---:|
| hasLeader | 540 | 540 |
| hasMsg | 1050 | 2620 |
| twoLeaders | 0 | 0 |

Property Q = one loop (s,property,s) per true property, 1590 distinct loops. Not a claim of native property proof or GTS event multiplicity. Distinguish raw typed binding census (e.g. many messages can satisfy hasMsg) from truth-labelled support. Deadlock completion C = one artificial loop per transformer deadlock, 33 loops; not a native event. Keep A, Q and C separate: A∪Q = 5394 labelled triples (candidate N), A∪C = 3837 labelled triples (candidate T). No completion in raw A; genuine self-forward loops retained. These reference relation policies do not prejudge GROOVE 8.0.0 CTL progression, LTL or fairness behavior. Actual native semantics and temporal denominator belong to G03.4.

## 4. Research-local finding G03.3-L04 — occurrence/support collapse

VERIFIED_CONDITIONAL_REFERENCE_MULTIPLICITY_DIVERGENCE; native disposition pending. Example state 4|0|4444 contains singleton follower P4 with four messages. Three legal bindings forward(4,1,4), forward(4,2,4), forward(4,3,4) yield identical graph and same rule-labelled self-loop. The equality binding is instead leader(4,4,4). Support count alone loses distinct action identity. All ten multiple-occurrence support groups and exact bindings persisted in summary. This extends G03.2-L05 and G03.3-L03: compare native direct admitted proofs, rule-event occurrences and GTS arcs as separately defined denominators; preserve semantic binding/anchor and source/target-local IDs. Native may quotient these differently, or suppress no-effect transitions. Such discrepancies must be preserved and investigated, not resolved by deleting expected rows or inflating counts. Do not infer native proof count from transition count. No new official MDP OI allocation.

## 5. Frozen files and executable verification

Headerless UTF-8 TSV, LF, final newline; ASCII lexical order of keys/rows.
- States: key, hasLeader binding count, hasMsg binding count, twoLeaders binding count, shortest distance, parent marker '-' for initial or full 4-column parent action (therefore 6 fields for root and 9 otherwise).
- Actions: source key, rule, comma-separated binding (creator; predecessor/deleted/successor for del-proc; holder/message/target for message operations), target key.
- Support, properties, completion: source key, label, target key. Completion label deadlock-completion is explicitly artificial.
- Summary: counts, scope, limits, shortest traces, layer census, multiplicity groups and cross-check metadata.

| File | Git blob | Rows (or lines) |
|---|---|---:|
| modern-reachable-reference.js | 1ef4cc7449c78d1bcc6dc26581ef2917b2a7de76 | 180 |
| modern-reachable-states.tsv | f4d9b4a7326cc3d37a65a855233656d8bd11fa90 | 1081 |
| modern-reachable-actions.tsv | 91f74937e9d296bde24142bdc0868f638d967ad7 | 3816 |
| modern-reachable-support.tsv | c68692a4c9edaa78fb8644dd4d9c984a67f51817 | 3804 |
| modern-reachable-properties.tsv | 930ff557f5e2dbb4035be7659214ddf70f14e634 | 1590 |
| modern-reachable-completion.tsv | 7d362ef862ce3152d97277021307be348a9f6919 | 33 |
| modern-reachable-summary.json | 1c3a13c53adbf0d5f82952d12215dedf799e4ba6 | 195 |
| verify-modern-reachable-reference.js | 24f242c1c3a693cbc225f4689d23de248ff6dd1a | 105 |

Exact three-implementation comparison: BFS action rows equal prior compact and relational generator occurrence rows over all 1081 carrier states (3816/3816 in each comparison), exact state keys and property support 1590/1590, deadlock completion 33/33. Independent round-wise fixed point and shortest rank calculation agree. Six internal certificate corruption cases rejected (missing, duplicated, spurious action; missing parent; missing state; wrong graph key). Separate frozen-file verifier compares complete row sets, validates stored parent ranks/closure/endpoints/support, recomputes BFS, and compares both prior generators with their original rule functions unchanged. Seven persisted-file corruption cases rejected (missing/duplicate action, missing support/property/completion, altered initial rank, altered summary count). The two negative suites are different test sets, not independent defect prevalence estimates. Source code and all frozen data retrieved from repository at c275ce3e54d26b4468217bbd24ba6f061fc6dbe8; exact verifier reexecuted on readback data: PASS_FROZEN_REFERENCE_EXACT_VERIFICATION. V8 executed JS function bodies and corruption checks; standalone Node CLI and filesystem wrapper not separately executed. CLI reproducibility command: node verify-modern-reachable-reference.js from this directory. Generator CLI writes its base summary without added cross-check metadata; full frozen summary was augmented by exact predecessor comparison in the investigation, and verifier independently checks that metadata. Do not overwrite frozen summary merely by rerunning generator. Verifier pins prior/current sources in Node wrapper; Git blob pins verified by connector readback in V8. No SHA256 computed for frozen TSVs; Git blob pins provide repository content identity.

## 6. Next gate: G03.3.3

Implement native direct discriminator replay of original grammar (singleton deletion, self-forward, self-election; no synthetic replacement), then bounded exhaustive modern GTS exploration. Explicitly record requested/effective exploration, collapse, control state, errors/open frontier, match bound, algebra, exact input fingerprints and immutable file inventories. Export complete typed graphs, direct proof/action bindings, rule-event and GTS transition records, property truth and proof/occurrence denominator independently. Native execution should not use these frozen files to generate transformations or prune frontier. G03.3.4 compares exact projection and relation row sets, differences and multiplicity, not only scalar counts; G03.3.5 closes scoped result. Broader migration/identity and temporal obligations remain open. No new workflow needed for this mathematical gate. Historical evidence and suspension remain unchanged.
