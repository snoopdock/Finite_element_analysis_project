# G03.4d C02 — Native guard-label serialization and census correction

2026-12-14 | Supplemental GROOVE research on main; MDP-HOLD-001 unchanged. Disposition C02_CORRECTION_AWAITING_HOSTED_VALIDATION. Native execution completed; independent post-hoc scoped artifact review passed all seven cells. Preserve original failed hosted result. No admission of C02 hosted success before new dispatch.

## 1. Failed hosted evidence and provenance

[Run 49381847148/job 151982341889](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49381847148/job/151982341889), main, attempt 1, dispatch f529fdeffd7198a4de706638fcfd7dfa6f8151e1. Four intervening commits since C01 correction 2e3945740bc18511ab927ef81337cfdd99053e08: eleven generated graphify files and one C01 reconciliation report. Eight selected implementation/reference pins checked at dispatch. 1095 job-log lines. All 66 tests and Python compilation pass, javac 0, bounded 0 with eight open states refused, complete native JVM 0. STOP closed 1081 states/5406 native occurrences, LTL_END same census, no open/error. All seven formula strategies RETURNED, actual LTL result verdicts agree with frozen reference. Original grammar before/after inventories identical, 15 files. Generator admission diagnostic exit 1 and exact source-predicted rejection: Temporal goals are handled by the model checking actions, not by exploration. Verifier exit 1, FAILED_REFERENCE_COMPARISON; four primary and one diagnostic cells qualified by hosted inspector, LTL-05 and DX-LTL-02 EVIDENCE_REVIEW_REQUIRED because guard labels cannot be parsed. No native LTL execution exception.

[Artifact 16803418835](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49381847148/artifacts/16803418835), 463535 bytes, independent SHA256 bed444ce2a0b2e00bb8059b57437a077240da5c959d1c7de4af0d5fdbe7f0b0d, 27 unique entries CRC valid, expiry 2026-12-28T20:12:30Z. Native log 95687 lines, 3844127 bytes, SHA256 4dad20cf0511b86a5b0b33c226a27bbb7a7732e7579bfc8044132066ae164dc0. [Failed campaign and review receipt](GROOVE-G03.4d-C02-failed-comparison-and-review-receipt.json), blob 7d239d8232069a8e665b6f72be3f05edb5a1b87a, records original component digests, exact observed results and independent review. Failed C01 compile archive remains separate and unchanged.

## 2. Research-local finding G03.4d-L01 — VERIFIED_NATIVE_GUARD_TEXT_SERIALIZATION_DEFECT

Pinned upstream nl-utwente-groove/code 77cf7e7b46933bba7a14f1ddb00babd8e86df414 verify/BuchiLabel.java blob 42a78fef26dff2d93a731e46f4ded1125fccee07, computeText: boolean first=true; first=false executed only inside if (!first), so unreachable flag update and no delimiter inserted. Actual B_EDGE rows LTL-05 -/[!hasMsghasLeader] mask 34, DX-LTL-02 -/[!hasMsg!hasLeader] mask 17 (two edges). Previous inspector splits on comma and rejects hasMsghasLeader or hasMsg!hasLeader. Pinned BuchiTransition.java 94c633773297cc4f17f4e8978c72c184a3fe002f uses structured label.guard().stream().allMatch on signed literals, not parsing text. Native masks agree with independently reconstructed conjunctions for all eight valuations, and actual native strategy checks agree on every graph state in exported campaign. Not a demonstrated native guard evaluation failure. Text labels must not be trusted as arbitrary lossless serialization. Scope: fixed disjoint three-atom vocabulary only. Do not generalize to arbitrary proposition names, calls, ambiguous tokenization, or infer literal content from native mask. Retain raw labels and compare independent mask.

C02 inspector accepts existing comma-separated labels and observed concatenated labels via full consumption of signed known-atom tokens (optional empty parentheses as previously supported). Reject unknown characters/literals, mixed delimiter formats, empty tokens, doubled negation. No source/upstream modification or native harness alteration. Seven new guard tests including actual masks 34/17, all-three conjunction and malformed inputs.

## 3. Separate harness census defect

In C01 inspect_formula, census variable e is overwritten by occurrence ID in loops unpacking LASSO rows. Published raw_edges field for negative cells LTL-02/03/DX-LTL-01 became 103/932/1153 instead of 19/46/28. Prior actual census check occurred before overwrite, hence disposition gates not affected; nevertheless reporting field incorrect. C02 retains raw_edge_count as separate variable and adds synthetic single-edge negative witness with occurrence ID 42, expected census 1. Preserve original reported erroneous values. No count or acceptance threshold weakened.

## 4. Independent post-hoc reconstruction and results

Separate local review uses exact prior compare_modern_core.py blob 6809890f522f2eed0e4ac69a68a9cb85b8e65b3c, locally copied corrected product helpers and independent orchestration. Reconstructs typed graphs, action proof signatures and edge/guard incidences, exact state/action/property/completion/depth fingerprints (five pins in receipt), listener census, actual graph closure and immutable inventory. Reopened exact G03.4a manifest 277b6d43dc660fb46e1abfe83c5d3b787f5fc392 and G03.4b certificate ba155ce4f592ae75b1a167a000091401002002be at dispatch, reconciled five formula texts/ASTs/reference verdicts used locally; diagnostic expectations from existing protocol. All seven actual native automata guard masks checked by independent token interpretation, full reachable product reconstructed; SCC acceptance and explicit ultimately periodic word formula evaluation checked. Every recorded product edge enabled, all recorded states reachable and closed-state support exact. All positive closures complete; five negative native projected graph words have valid accepting lifts through recorded native product graph, not original native search-stack identity. Original artifact evidence unchanged.

| Cell | Verdict | Full product states | Full support | Accepting SCCs | Native states / closed | Raw edges / support |
|---|---|---:|---:|---:|---:|---:|
| LTL-01 | true | 1081 | 3849 | 0 | 1081/1081 | 4515/3849 |
| LTL-02 | false | 690 | 2499 | 111 | 19/0 | 19/19 |
| LTL-03 | false | 1771 | 8847 | 111 | 44/2 | 46/46 |
| LTL-04 | true | 1595 | 6496 | 0 | 1595/1595 | 7136/6496 |
| LTL-05 | false | 1192 | 4045 | 5 | 143/111 | 298/260 |
| DX-LTL-01 | false | 1595 | 6496 | 32 | 24/4 | 28/28 |
| DX-LTL-02 | false | 1128 | 3971 | 1 | 29/5 | 29/29 |

LTL-02 prefix 1 cycle 2; LTL-03 prefix 5 cycle 2. LTL-05 prefix 11 to 14|1|4004, native empty cycle, explicit C and accepting lift. DX-LTL-01 prefix 6 to 4|1|0004, native empty cycle, explicit C and accepting lift. DX-LTL-02 prefix 4 to -|0|0000, native empty cycle, explicit C and accepting lift. Terminal witness matches forced-recurrence certificate. Native null completion handled by these actual runs; do not infer general null-safe implementation. Full product support distinct graph occurrence/product endpoint triples; not native storage list count. All seven local review dispositions qualified within post-hoc scope, not full hosted C02 gate.

Local independent review script SHA256 9ea8e01930985d23fb2d3156174124615776093f8111f9a1e7dfc0a79d9a5b70, result SHA256 5bcc3a5acfd4cca7ee428579dcfe501c9a7a457bebe3c2b5a3e9e3e5fadac51a. Local portable package retains original archives, source helper copy, independent review script/output and controls. Not committed as binary archive or claimed permanent storage. Full committed inspector and original native JVM not rerun locally. No new source-to-binary rebuild.

## 5. Native capability findings (research local)

G03.4d-L02 VERIFIED_NATIVE_PRODUCT_EQUALITY_HASH_CONTRACT_FAILURE: different Buchi target fixture equality true both directions, hashes 605479719 and -1063385398; reflexive true, unrelated type false. ProductTransition.java 9b3f74f7a8913e0ae2fb612b222a476a6f9f6a68 omits target in equals, includes in hash. Do not use native equals/hash for semantic support identity; preserve source/target and exact underlying occurrence.

G03.4d-L03 VERIFIED_NATIVE_PRODUCT_NULL_API_FAILURES: distinct null-transition equality, successor selection on open null-completion edge, and reflective closed lookup fixture all throw java.lang.NullPointerException. Source ProductTransition and LTLStrategy 7cf7910178a808209f396723e02738d6a37cde40. Isolated controls, not formula search failures. Terminal counterexamples in actual formula runs successfully projected and independently lifted. Exclude general null-safe API capability; explicit completion tag required.

G03.4d-L04 VERIFIED_NATIVE_PRODUCT_REPEATED_APPEND: identical transition appended twice retained twice. Actual LTL-01 146 repeat expansions/666 excess list entries; LTL-04 141/640; LTL-05 14/38. Total 301 repeated expansions and 1344 redundant appends across seven searches. Raw list multiplicity distinct from relation support; actual occurrence identity retained. Not evidence of incorrect verdict or performance ranking.

G03.4d-L05 VERIFIED_GENERATOR_TEMPORAL_ADMISSION_BOUNDARY: actual Generator route rejects quoted temporal goal with source-predicted message, exit 1. Not native formula verdict. Direct closed-GTS LTL route distinct from ordinary Generator and GUI/on-the-fly routes. No native fairness, N_TOTAL or derived atom admission.

## 6. Correction validation and next dispatch

Inspector C02 blob 99935f5e3aa5aefac3c278adfd1739f05778f1fc, commit a051db5bbab62437adb52f2f5c4e1f76a84eeaf8. Tests final blob 4bf9063972f438ced025f0dd05f2d4da339e5d64, commit 8ab4f8a8694c603adf5d981d720f729a39ef4177. All 27 local focused controls pass; exact test blob and previous graph core Git hash-object verified. Copied helper and inspect_formula bodies compare nonblank-line normalized FNV-1a 20ea6f62 (6591 chars) and 1517ce53 (5559 chars) to repository readback; not full-file cryptographic identity. Added eight tests total relative C01. Local log SHA256 578e38cc96efb712e6dbea8d71b4eb32bbb019a65cb1e335073510d2c211338a. New hosted denominator 74 tests (8+7+19+13+27). No Java, formula, original grammar, reference, seed, workflow, timeout, heap, production or stage1 changes.

Start a NEW [GROOVE - G03.4d Modern Native LTL](https://github.com/snoopdock/Finite_element_analysis_project/actions/workflows/groove_modern_ltl_qualification.yml) on main, no inputs. Do not rerun old commit. Require full corrected hosted pipeline and artifact readback before formal gate closure. No new official MDP OI entries; preserve all research-local findings and original failed campaign receipts. MDP remains suspended.
