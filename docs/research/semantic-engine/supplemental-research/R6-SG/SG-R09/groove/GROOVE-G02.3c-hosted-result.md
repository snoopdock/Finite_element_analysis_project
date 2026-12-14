# G02.3c — Historical native GTS exploration: hosted result and independent artifact inspection

2026-12-14 | Separate GROOVE research on main. MDP-HOLD-001 unchanged. Status PASS_SCOPED_NATIVE_EXPLORATION; G02.3d/e final correspondence and closure qualification pending.

## Evidence identity

[Run 49201233593 / job 151359056087](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49201233593/job/151359056087), attempt 1, all eleven reported steps successful. Dispatched main 53ac87edfbf3cbc36acba300eacafb81f273b1d0, one commit ahead of d84c3132a6b379132aeeab8495cb89323efb78a2; compare confirms only nine generated branch-graphify-results files changed. Exact dispatched blobs: HistoricalExploration.java f8979228988e0a82582cb44bb1160a2df52c63b7; compare_native.py a9974d47266be2a4e57e66f8ac5a8ae8778b4f58; explore.py f78e9dc77868fefc83d7b6c63f6e61b86a64096a; test_native_comparison.py d4a921cbc25519660802c141a6843725fe03c15b; frozen reference relation 502296b81330c12f25c8f73930865018dbff3468.

Eight pin regressions and seven comparison regressions passed. Stable GROOVE 5.7.0 / Java 1.8.0_514, exact archives admitted, G02.2 requalification 696 checks/65 applications passed, native exploration and comparison exit 0. Grammar inventory identical before admission, after admission and after exploration. No altered limits or input semantics. Native caps 1000 states, 10000 applications, 1000 rounds, 180s, 1024 MiB.

[Artifact 16712891673](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49201233593/artifacts/16712891673) downloaded using connector, locally read as ZIP. Size 115131, SHA-256 independently computed 76eb0973e97671a8e2ec06fc3a050d1180d266d817b37172a74adfd1147e4a85, agrees with API and upload log. CRC checks all 24 files passed. native-exploration.log 2074925 bytes, independently computed SHA-256 0973f176bf6684d67a7f49e802566c81a63097247790a1eb0a3e5e46a8488aa9. Receipt comparison object matches separate native-comparison.json. The raw ZIP is not duplicated into repository; GitHub retention 14 days; owner should retain downloaded copy. [Machine-readable review](GROOVE-G02.3c-hosted-receipt.json) preserves job receipt and independently computed review summary.

## Results

| Quantity | G02.3b prediction | Native |
|---|---:|---:|
| Projected states |240|240|
| Native state count |not assumed|240|
| create-msg |308|308|
| forward |344|344|
| discard |130|130|
| leader |24|24|
| Total transformer arcs |806|806|
| Raw del-proc candidates |720|720|
| Admitted del-proc/discard2 |0|0|
| Transformer deadlocks |1|1|

Native exploration completed after 16 rounds, 1164 applications, all 240 exported states closed, done, present, non-error, non-absent, non-transient, non-internal, non-trial; native marker G02.3C_NATIVE_CLOSED. No early stop at predicted counts. Zero invalid projections, missing/extra states or arcs, nontrivial projection fibres, per-native-state differences, or reported anomalies. Unique prime frame identity 0 (c0), actual frames 1 (c2) on 239 states and 2 (c3) on one; all prime and actual value stack texts empty. The projection is bijective on exported state set. Exact projected labelled transformer relation agrees with frozen independently derived G02.3b. This is profile-specific native evidence, not proof for arbitrary grammars or 5.7.0+ originating development build.

## Property self-loops and deadlocks

358 property transitions in addition to 806 transformer arcs = 1164 native transitions. Exactly one hasMsg self-loop on each of 238 satisfying states; exactly one hasLeader self-loop on each of 120 satisfying states; no twoLeaders transitions. This is per-state correspondence, not merely aggregate count. Native state 239 projects to (1,4,4,4,4) and has only hasLeader and hasMsg self-loops. Unique transformer deadlock, no native zero-outdegree state. Distinguish query observability from transformer progress; temporal interpretation must explicitly account for property self-loops and fairness. No CTL/LTL verdict established here.

## Independent local inspection of downloaded raw evidence

A separate Python inspection (local, not the hosted compare_native.py) parsed all 240 S, 2812 N, 4304 E, 1164 T, 1164 W, 1164 APPLY, 720 Q, 480 D records. Reconstructed semantic carriers, verified exact flags/attribute edges/ring/ownership and four integer values, compared distinct projected state and arc sets to independently generated product relation, checked exact property loop set and Boolean query receipts, per-phase rejected deletion counts and zero raw discard2 in reachable carrier. Replayed reachability from native ID 0, all 240 reached, max BFS depth 15. Independently reconciled application anchor and control step text with all 1164 W witnesses. Parsed proof and partial morphism maps: 3962 proof-node entries and 2788 proof-edge entries; anchor subset of proof, mapped proof edges present with consistent endpoints, proof node references present or jbool:true computed guard, selected message/creator agrees with actual transition delta. All 1164 partial morphisms preserve mapped semantic node identity, injective node and edge images, incidence and labels, and expected deleted/created node/edge counts. 567 transitions marked symmetry (269 create-msg, 168 forward, 130 discard). Such symmetry is native quotient evidence: morphism may map object identifiers across isomorphic stored target, not a deletion/creation claim by itself.

Local review is bounded to this exported format and data; uses source-derived product relation, not an independent full GROOVE matcher or proof checker. Proof guard truth and NAC coverage inferred from carrier relation and native receipts, not separately evaluated for every possible candidate by this local script. Textual witness checks do not prove native isomorphism algorithm correct or reconstruct all rejected proof trees. Local inspection script and JSON downloadable in conversation; script not committed in this step. No independently repeated native execution or formal closure theorem. Do not equate complete exploration receipt with final G02.3e qualification.

## Disposition

G02.3c achieved. Recommend G02.3d structural and transition correspondence: durable reproducible raw-artifact verifier (including exact input digest, strict edge-role and rule-specific witness checks, mapping of symmetry witnesses, mutation-negative controls, property observation classification), reconcile both complete labelled relations and native multiplicities; then G02.3e closure qualification and G02.4 temporal verification with explicit path semantics. No stage1 writes, no original grammar changes, no frozen MDP changes. Earlier 1020/1080 G01 models retained as conditional historical experiments, superseded for native correspondence by G02.3b. No official MF/OI allocation.
