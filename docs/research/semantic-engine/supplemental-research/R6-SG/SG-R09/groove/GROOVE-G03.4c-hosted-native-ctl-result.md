# G03.4c — Hosted modern CTL qualification result

2026-12-14 | Supplemental GROOVE research on main under MDP-HOLD-001. Disposition PASS_SCOPED_NATIVE_CTL_WITH_EXPLICIT_EQUIVALENCE_EXCLUSION. Close G03.4c within the frozen contract; exclude raw equivalence and incomplete-model verdicts from qualified use. No native LTL or general solver qualification.

## Provenance and evidence

[Run 49374179104/job 151954863218](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49374179104/job/151954863218), attempt 1, main, head 0ce8d9374e233a1187d7a2a6b38fa4fcb61a5a60, completed success, all 14 steps passed, 917 job-log lines. One intervening generated graphify commit only (nine generated files) since protocol a284e438d249bbc61ac7193591714ba4f74180db. All ten protocol implementation/reference pins readback-verified at dispatch SHA. Java 21.0.13.1+2-LTS, runner image 20261129.29.1, runtime PASS_SCOPED_CLI. Original pinned 8.0.0 distribution and grammar admitted by hosted archive fingerprint checks, 15-file grammar before/after inventory byte-identical. No independent distribution rebuild or fresh JVM execution in review.

[Artifact 16799739223](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49374179104/artifacts/16799739223), 566619 bytes, independently recomputed SHA256 8580fad2916085cbf423ba9c8fa024b01f35df34bbae0561d83ea5fd01fd7f72, all 28 unique ZIP entries CRC valid, expiration 2026-12-28T19:34:57Z. [Machine-readable hosted review receipt](GROOVE-G03.4c-hosted-ctl-receipt.json), blob 374b979a56c2d88355417fbde7f285168682bae2. Original native receipt and comparison JSON retained in artifact, not altered. Local portable review bundle includes actual archive bytes and independent review implementation/result; not uploaded as binary to repository. Retain independently of artifact expiry.

## Native closure and structural requalification

47 regression tests pass (8 archive, 7 classpath, 19 prior export, 13 CTL helper); empty javac log, compilation/native/verifier exit zero. Bounded CTL campaign refuses eight open states, no CTL/SAT/begin/end results; complete campaign STOP false false 0 0 0 1081 5406 1081 5406, CTL_END 1081 5406 33 0 1081 5406. Exact retained closure and immutable grammar. Original native GTS 3816 BINARY transformation occurrences and 1590 FLAG property occurrences. Totalized wrapper exposes same native edges and adds 33 BINARY self-loops at precisely transformer-deadlocked states, not native transitions. Exposed occurrences 5406/5439 and BINARY counts 3816/3849 on A_RAW/T. Source graph snapshots and statuses unchanged by CTL per harness.

Independent local Python review of 129867 native log lines: reconstruct 1081 typed state graphs (10638 node and 14961 edge rows), exact canonical keys and reachable graph, all 5406 transition proof signatures, 12987 rule-edge match entries, 1858 actual off-graph Boolean images, all numeric guard predicates. Match rule-local signature, incidence, labels, roles and type; verify listener state/edge identities, exact source/target bindings, property representatives, final/deadlock equality, and shortest depth. Five relation/projection Git blob identities match G03.3.4a: actions 91f74937e9d296bde24142bdc0868f638d967ad7; support c68692a4c9edaa78fb8644dd4d9c984a67f51817; properties 930ff557f5e2dbb4035be7659214ddf70f14e634; completion 7d362ef862ce3152d97277021307be348a9f6919; state property/depth projection 49751b94b1ddb2796e44ff0071145569fbdd31ec. Not new direct application/comatch requalification. Verify actual facade edge proposition strings correspond to rule names, original node index and observation rows identical across wrapper and base, exactly one artificial self-loop at each deadlock. No extrapolation to arbitrary facades or grammars.

## Exact temporal results

Local independent set computation over actual native converted AST and reconstructed graph agrees with hosted reported missing/extra sets for all 54 results, including both failures. 39162 SAT rows independently checked for valid unique state identity, initial membership and cardinality. Separate V8 readback rehashed exact frozen G03.4b certificate ba155ce4f592ae75b1a167a000091401002002be using Git blob SHA1 (known-vector tests and full certificate hash), expanded sorted canonical satisfaction keys and checked all 24 primary/probe set fingerprints against native local review. This is fingerprint equality, not just counts or an impossibility-of-collision proof. Receipt records every cell's observed and standard set identity. Local review uses exact prior compare_modern_core.py (6809890f522f2eed0e4ac69a68a9cb85b8e65b3c), separate review_ctl_artifact.py SHA256 31d987b7b661ef57fad726c58a2cc09d445f04b7d5ec11ed373081e5836fc847, independent-review.json SHA256 6853092225ed47e82c4b21a853eab4d803adbedccef2efb3480287ae4e9ad0ca. Exact full committed inspector was not rerun locally; 13 helper tests rerun on prior copied helper prefix and exact test blob. Local review source and complete outputs preserved in portable evidence, not committed as new repository verifier. No local adversarial testing of new independent script.

| Formula | A_RAW | T | Initial |
|---|---:|---:|---|
| CTL-01 AG !twoLeaders | 1081 | 1081 | true |
| CTL-02 AG EF hasLeader | 988 | 988 | false |
| CTL-03 AF hasLeader | 544 | 544 | false |
| CTL-04 EG !hasLeader | 537 | 537 | true |
| CTL-05 leader persistence | 1081 | 1081 | true |
| CTL-06 next-message guarantee | 788 | 788 | false |
| DX-01 AX true | 1081 | 1081 | true |
| DX-02 AX false | 33 | 0 | false |
| DX-03 EX true | 1048 | 1081 | true |
| DX-04 EX false | 0 | 0 | false |
| DX-05 AF false | 0 | 0 | false |
| DX-06 EG true | 1081 | 1081 | true |

All 12 primary native cells and all 12 probes exact; six atom controls exact (hasLeader 540, hasMsg 1050, twoLeaders 0 each route). These directly confirm the scoped raw deadlock convention and explicit totalization separation. No native N_RAW/N_TOTAL or derived-deadlock-atom qualification. Of 32 primary CTL cells 12 native-qualified, 20 reference-only; all 16 LTL cells remain reference-only until G03.4d (fairness remains explicitly reference-only).

## Research-local findings and exclusions

G03.4c-L01 VERIFIED_NATIVE_RAW_EQUIVALENCE_DEFECT. Both B10 false <-> true and B11 true <-> false returned all 1081 states instead of none; exact raw and converted AST EQUIV(FALSE,TRUE) and EQUIV(TRUE,FALSE) respectively. Equal-operand B09/B12 correct; implication and reverse implication 4/4 each correct; all 12 safe-form controls correct. Native raw truth-table correctness 10/12, 12/12 safe, 52/54 standard-correct overall, zero unexpected discrepancies/source prediction deltas. Reopened upstream CTLMarker.java blob 2ffc282c87359c2389bd0757068cf7a50ed98e5f at source commit 77cf7e7b46933bba7a14f1ddb00babd8e86df414 lines 308–325: computeEquiv uses arg1.get(i)==arg1.get(i) rather than comparing arg2. Native unequal-operand experiment confirms predicted behavior, not independently rebuilt source identity. Exclude raw EQUIV, do not claim raw operator conformance; safe form only within tested scope, any adapter normalization must be explicit, provenance-bearing and independently validated. No upstream change. Historical six mismatches now two, not a fully corrected Boolean backend.

G03.4c-L02 VERIFIED_NATIVE_PROGRESSION_COMPLETION_BOUNDARY. Exact AX false set equals 33 raw transformer deadlocks and empty after explicit totalization; EX true complement on raw versus all after totalization. Same primary set results here do not imply general invariance. Built-in GTS route and wrapper route qualified separately; preserve completion identities and distinguish FLAG valuations from BINARY progression.

G03.4c-L03 VERIFIED_CLI_INCOMPLETE_MODEL_VERDICT_BOUNDARY. Actual directory CLI ModelChecker -ctl 'EF hasLeader' returns exit 0, 1081 states/5406 transitions, satisfied. Custom -g -x bound=initial with identical formula returns exit 0, 9 states/8 transitions, violated. Native API bounded control explicitly rejects corresponding open frontier. Source CTLModelChecker.java 750b6b9b9d2839314c8de93116f3398c6d0bff32 lines 105–151 distinguishes explicit caller config vs directory full exploration, then directly constructs marker. This is a demonstrated route/closure hazard, not a claim that evaluating the partial graph is intrinsically wrong. Exit 0 and printed verdict do not certify closure. Require explicit closure certificate for complete-model admission; custom bounded result remains unqualified. Directory CLI test has count/verdict evidence only, not full exact route-level graph/set verification. -ltl F hasLeader returns exit 1, unknown options; no CLI LTL claim. Historical CLI limitations preserved. Generator LTL separate route deferred.

These are scoped research-local findings, not new official MDP OI entries or production changes. No formula/input/reference revisions.

## Gate and next phase

G03.4c admitted with explicit raw equivalence exclusion and CLI route boundary. G03.4d must test five ordinary T-profile LTL candidates, independently certify actual native product progression and acceptance, retain null completion separately from native transitions, check projected graph lasso versus complete product witness; positive claims require closure/absence-of-accepting-cycle evidence and reference agreement. ProductTransition equals/hash/null and ProductState append/repeated expansion source risks require actual discriminator controls, not assumed failures. Keep native Generator LTL and direct API distinct; no fair or N_TOTAL native promotion. Existing timeouts, heap, original grammar and frozen reference unchanged. MDP remains suspended.
