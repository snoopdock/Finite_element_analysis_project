# G02.4d-C01 — Native product multiplicity discrepancy and append-ledger qualification

2026-12-14 | Separate historical GROOVE investigation on main; MDP-HOLD-001 remains suspended. Status CORRECTED_PREFLIGHT_PASSED_LIVE_REVALIDATION_PENDING. Original run failure retained, no retrospective PASS.

## Original evidence

[Run 49284271350 / job 151634730861](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49284271350/job/151634730861), attempt 1, main 485dfa816aa1027e5db779eed5392acd7b89e0a1; original G02.4d commit c8b019e1b6453767f5afe60e4cee6d8224c27f48 followed only by generated graphify records. All original G02.4d sources and frozen input identities checked at dispatch. Java8, exact binary SHA256 c8f879793d0936543963bb849ffc82109cfc6c796c115a42f79db4c50a50bd93 and grammar a2a1f146c3d689001d96f02acd9fa468658520a2a6ca57e754bd331b3ec5ce71 acquired; grammar inventories identical. All six native JVM processes completed before verifier stage. First verifier failed at line 77 (native product subset and multiplicity); controller stopped, formulas=[] and CLI diagnostics not executed. No timeout or native JVM failure. Original artifact [16748939974](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49284271350/artifacts/16748939974), 225122 bytes, SHA256 dff4310ba2c1e11171c8848ef932fea2b5af39250eaba1d145c30ff87826f6b2; 16 unique entries, CRC passed. Preserve raw artifact externally before expiry. All six raw log hashes and reconstructed witnesses in g024d-c01-review.json.

## Observations

| Formula | Native verdict | Native product states | Stored occurrences | Distinct edges | Complete product states / edges | Open | Steps |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 | true | 240 | 907 | 807 | 240 / 807 | 0 | 265 |
| 2 | false | 11 | 11 | 11 | 144 / 480 | 11 | 3 |
| 3 | false | 27 | 29 | 29 | 384 / 1767 | 27 | 7 |
| 4 | true | 359 | 1553 | 1457 | 359 / 1457 | 0 | 383 |
| 5 | true | 244 | 915 | 811 | 244 / 811 | 0 | 270 |
| 6 | false | 80 | 90 | 90 | 359 / 1457 | 77 | 26 |

Local review using exact prior verify_g024c.py (ad6666747c092e9293024f65a32d323b7ff7d157) independently validates all six live graph carriers, closure receipts, exact 240/806/358 relation, and 4560 actual guard evaluations against exported guard literals and semantic atoms. Reconstructed exhaustive product per native automaton, exact support subsets for all six, full support and carrier for positives. No unexpected distinct product edge. Three negative products contain actual reachable accepting cycles; independent projected trace checks confirm violation. Formula 2 prefix length 1 / cycle length 2, formula 3 prefix 6 / cycle 2, diagnostic 6 prefix 25 / cycle 1; last contains actual native null-transition completion at (1,4,4,4,4). Raw result state/transition counts 3/2, 7/6, 26/25; no explicit closing edge or Büchi cycle designation in result export. In diagnostic 6 completion is absent from raw RT but present in actual X. Hence reconstructed lasso is not engine-emitted lasso. Do not treat raw result state list as complete acceptance certificate; G02.4a-L04 supported in this profile, retain distinction and recheck in corrected run.

Positive formula 1 contains 100 excess edge occurrences across 25 product sources; formula 4 has 96 across 24; formula 5 has 104 across 26. Each such source has exactly double every expected outgoing edge, no mixed multiplicity within those source blocks, no unexpected semantic edges. Sum of inferred whole-block expansions equals actual doNext step count (including four zero-outdegree sources in formula 5). Negative cases have no excess and only expected partial search. This is native storage behavior, not an increase in mathematical product relation or a proven incorrect LTL verdict.

## Source-based cause and correction

Pinned source [LTLStrategy.java](https://github.com/nl-utwente-groove/code/blob/ef6db92181efb45a4a482c78668d147cf62fc002/src/groove/explore/strategy/LTLStrategy.java): doNext explores product state; exploreState enumerates enabled Buchi edges and BINARY system edges, calls addTransition; addTransition appends new ProductTransition to the source whenever source is not closed. A revisit of an open state can therefore append an entire enabled block again. [ProductState.java](https://github.com/nl-utwente-groove/code/blob/ef6db92181efb45a4a482c78668d147cf62fc002/src/groove/verify/ProductState.java) stores outgoing product transitions in a list. Whole-block multiplicities and step totals are consistent with that mechanism. Original run did not export expansion chronology, so exact scheduler sequence and source-closed-before status are not proven. G02.4d-L02 recorded as observed repeated product-edge storage, mechanism source-supported pending step evidence. Do not attribute this to ProductTransition.equals (G02.4d-L01), patch binary or infer semantic unsoundness from duplicate storage. Potential complexity/resource implication, no benchmark or general performance claim.

Correction C01 changes observer and evidence checker only. Observer obtains current ProductState before calling super.doNext, snapshots its transition list by object reference, records STEP (sequence, graph and Buchi IDs, closed-before, size before and after, acceptor done), APPEND (sequence, target graph/Buchi IDs, rule); verifies old prefix retained by object identity, correct underlying BINARY progression or completion. No alteration to native strategy, scheduler, acceptor, translation or data structures. No source patches, no modified grammar or binaries.

New g024d_expansion_audit.py preserves exact expected per-source enabled-edge multiset. For each nonterminal open expansion require equality to full enabled block, closed expansion adds nothing and must have been visited, final counterexample step may append a subset only; enforce sequential steps, stop chronology, per-source size continuity and exact appended occurrence census. Sum of all recorded blocks must equal original exported native product multiset. Positive run additionally requires all product sources visited, exact semantic edge support and carrier, zero open, no next, no counterexample, no accepting cycle. Negative requires actual accepting lasso and frozen formula agreement. No blanket set conversion or tolerance for unexplained repetitions; every repeated occurrence must be explained by a complete repeated expansion block, except allowed final partial. Native list multiplicity and semantic edge support both preserved separately. The ledger validates occurrence accounting, not an independently proven DFS schedule or every colour/stack invariant. No cap or timeout increase, controller and workflow unchanged.

## Tested preflight

Exact corrected HistoricalLtl.java blob d28df7f7a6ff1bb7766edf02fcc9b4d28f22d004 compiled locally via Java21 javac --release 8 against original manifest-ordered pinned 5.7.0 JARs, original known missing JUnit entry excluded. No live Java8 rerun locally. Exact corrected verifier and revised test blobs verified against local files. Executed updated synthetic full-product integration using original G02.4c archive and actual hosted native automaton-preflight log, six expected verdicts, 11/11 adversarial controls rejected. Separate review_g024d_c01.py executed against downloaded failed run, constructs explicitly synthetic expansion ledgers from observed per-source multiplicities, tests all six ledgers and rejects 9/9 targeted corruptions. Synthetic ledger chronology not actual recorded chronology; no qualification upgrade. Test evidence includes lost step, incorrect delta, unaccounted extra occurrence, missing append, invalid edge, early stop, append to closed source, final multiset mismatch, omitted negative stop. Integration test log and full local review JSON preserved exactly. Local review does not rerun frozen JSON checks; frozen blob pins independently verified at dispatch and original host reached verify_product after check_frozen for formula 1. New hosted run must verify all six against frozen files.

Reproduce review: python review_g024d_c01.py /path/to/groove-g024d-historical-1.zip review.json
Reproduce synthetic integration: python test_g024d_product.py /path/to/groove-g024c-historical-1.zip /path/to/automaton-preflight.log

## Next gate

Dispatch same workflow freshly on main (not rerun old commit), exact corrected observer, actual STEP and APPEND receipts for all six. Preserve original discrepancy, never demand fixed repeated-block counts because scheduler order may differ. CLI probes remain unexecuted in original failure; examine corrected run separately. G02.4d remains pending live revalidation, G02.4e not begun. Stage1 observed 905c52a8c1b38b4612b911d793e6c0f3bda23360; no writes there. MDP remains suspended.

## File identities
- HistoricalLtl.java d28df7f7a6ff1bb7766edf02fcc9b4d28f22d004
- verify_g024d.py d9ee8b8426476d7c274c98e28f7df1a5b418918f
- test_g024d_product.py 2093a85acb2465d4f89eb81e9164640e986972c3
- g024d_expansion_audit.py e7511ab1365a46293546832c9de3333bc4372fb7
- review_g024d_c01.py 0df48b511460281eacf15c3de7dbc3ff71631dc1
- g024d-c01-review.json 3a55030508ee681d64bd4e0b07ab45db0d05beea
- g024d-c01-integration-preflight.log 36bcc8a669d7f53989cd1de63d6ea8cc30045664
