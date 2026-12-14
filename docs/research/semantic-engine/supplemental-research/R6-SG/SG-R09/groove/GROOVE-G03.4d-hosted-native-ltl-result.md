# G03.4d — Hosted modern LTL qualification result

2026-12-14 | Supplemental GROOVE research on main; MDP-HOLD-001 unchanged. Disposition PASS_SCOPED_NATIVE_LTL_WITH_EXPLICIT_PRODUCT_API_EXCLUSIONS.

## Provenance and closure

[Run 49384935818/job 151993322566](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49384935818/job/151993322566), attempt 1, exact dispatch ceec822f3df12d79371e4b2b55ad12970609011a, all 15 steps successful, 1145 job-log lines. Nine selected dispatched implementation/reference/failed receipt pins reopened and matched. 74 tests pass (8+7+19+13+27), Python compile and javac pass, runtime PASS_SCOPED_CLI Java21.0.13.1+2-LTS image 20261129.29.1. Bounded control refuses eight open states without LTL evidence. Complete native exploration and seven formula searches return; zero open/error system states, 1081 states, 5406 retained occurrences (3816 BINARY,1590 FLAG), immutable 15-file grammar before/after. Native and verifier exits 0. No Java, formula, original grammar, reference, seed or execution-limit changes since C01; C02 corrected Python guard parsing and raw-edge reporting.

[Artifact 16804903385](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49384935818/artifacts/16804903385), 464234 bytes, SHA256 40e6abb3cbbfc8b45d320004996f64fb7b2a2d676a8949c97e33dc4f810afd8d, 27 unique entries all CRC valid, expiry 2026-12-28T20:27:40Z. [Hosted review receipt](GROOVE-G03.4d-hosted-ltl-receipt.json), blob a094c5df6628a8e03ea46aaf40bd36c48b076c8c. Original failed C00/C01 artifacts/receipts retained separately; C02 report [guard-label and census correction](GROOVE-G03.4d-C02-guard-label-and-census-correction.md) and its original failed comparison receipt unchanged.

## Independent artifact review

Local rerun of separate review implementation against fresh artifact, using exact compare_modern_core.py blob 6809890f522f2eed0e4ac69a68a9cb85b8e65b3c and copied corrected LTL helper functions. All five relation/projection fingerprints match G03.3.4a; 95687 native log lines, 12987 rule-edge match entries, 1858 guard images checked. Verify closure, listener census, exact rule proof signatures, canonical relation, native guard labels/masks, reachable product graph, closed-state support, product counts and acceptance. Full reconstructed products and native projected lassos checked against frozen formula ASTs. All seven local result objects exactly equal earlier independent C01 post-hoc cell results. Compare every disposition/verdict, full product census/accepting SCC count and native product census/repetition/storage with fresh hosted comparator. Raw log bytes differ; no raw-log identity or cross-seed reproducibility claim. Local 27/27 focused controls pass with exact test blob 4bf9063972f438ced025f0dd05f2d4da339e5d64. Local review script/result digests and complete component hashes in portable evidence; selected component hashes in receipt. Full committed inspector executed hosted, not rerun locally; local copied helper segments not claimed as full-file byte identity. No fresh native JVM execution or upstream rebuild in review. Independent review is computational cross-check of exported evidence, not an independent LTL translator.

| ID | Native/reference | Complete product states | Support | Accepting SCCs | Native states / closed | Raw edges / support |
|---|---|---:|---:|---:|---:|---:|
| LTL-01 | true | 1081 | 3849 | 0 | 1081/1081 | 4515/3849 |
| LTL-02 | false | 690 | 2499 | 111 | 19/0 | 19/19 |
| LTL-03 | false | 1771 | 8847 | 111 | 44/2 | 46/46 |
| LTL-04 | true | 1595 | 6496 | 0 | 1595/1595 | 7136/6496 |
| LTL-05 | false | 1192 | 4045 | 5 | 143/111 | 298/260 |
| DX-LTL-01 | false | 1595 | 6496 | 32 | 24/4 | 28/28 |
| DX-LTL-02 | false | 1128 | 3971 | 1 | 29/5 | 29/29 |

Both positive cells have exact complete native product support, all closed, no accepting SCC. All five negatives have actual native result plus verified graph occurrence continuity, formula violation and accepting lift through recorded native product. LTL-02 prefix/cycle 1/2, LTL-03 5/2, LTL-05 prefix 11 to 14|1|4004, DX-LTL-01 prefix 6 to 4|1|0004, DX-LTL-02 prefix 4 to -|0|0000; last three native empty graph cycles separately reconstructed as explicit completion C and verified accepting lift. No claim to exact original internal search-stack trail. DX-LTL-02 confirms the forced terminal case, not general null safety.

## Capability restrictions and findings

G03.4d-L01 native multi-literal guard-text serialization defect confirmed; corrected scoped strict decoder and independent truth tables passed hosted and local. No general arbitrary-atom parser qualification. G03.4d-L02 native equality/hash contract defect confirmed again (distinct Buchi targets compare equal, hashes 605479719/-1063385398); preserve explicit product endpoint plus graph occurrence identity. G03.4d-L03 all three isolated null API failures reproduced (equals, next, closed lookup); do not infer general null safety from successful formula searches. G03.4d-L04 append behavior and actual repeat storage confirmed, 301 repeated expansions/1344 duplicate excess list entries; preserve raw count and semantic support separately. G03.4d-L05 Generator ordinary exploration route rejects temporal goal as predicted, exit 1 and explicit message. All seven direct closed-GTS searches returned without exception. These findings do not establish incorrect temporal verdicts for these tested cells or generalized performance rankings. No upstream change.

Formal gate: five primary T-profile LTL cells and two diagnostics qualified for this exact direct closed-GTS route. Eleven other frozen LTL cells remain reference-only (six N_TOTAL, derived-atom LTL-06 on T, four WF1_CLASS). On-the-fly/GUI, generic Büchi translation, arbitrary formulas, raw equivalence and unsupported CLI routes not admitted. No production authorization. G03.4d complete. G03.4e consolidates the exact 48 primary temporal cells and capability restrictions; G03.5 historical-modern overall dossier remains distinct. No stage1, MDP resumption or official OI allocation changes.
