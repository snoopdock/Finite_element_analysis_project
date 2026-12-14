# G03.2b — Hosted compatibility discriminator result

2026-12-14 | Separate owner-authorized GROOVE research on main under MDP-HOLD-001. Disposition PASS_SCOPED_COMPATIBILITY_DISCRIMINATORS. G03.2b closed only for the frozen bounded protocol. No stage1, original grammar, historical reference, production integration or MDP resumption changes.

## 1. Evidence chain

[Run 49327039229 / job 151785614154](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49327039229/job/151785614154), attempt 1, main, conclusion success. Dispatched SHA 368311c5d835a6942ca485b1a48124b528c78b98; one intervening commit from protocol 0c5042cb0d404ecbbcda6d8f2d62b94e306f38e5, eight generated branch-graphify-results files only. All five implementation blobs directly read at dispatched SHA and equal frozen pins: ModernSemantics.java 46097c0fb100bcbeaddc0c28fed92cac34e6e813; modern_semantics_fixtures.py 86c1d22c95ccde42e7cc2cc7ab92c3765a4fba74; test_modern_semantics_fixtures.py 3fe7ef0fdd1428d80f9b52a76162fcb08c8fb193; admit_semantics.py 8938208fc77ae3bbdf45d1d0588dcbacf65bee13; workflow 02922ce70db704801593c4b86726963c5465cf33. Complete 769-line hosted job log retrieved. [Artifact 16775910549](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49327039229/artifacts/16775910549), 34242 bytes, independently downloaded and rehashed SHA256 2fe96fec94a86e856ae9dcf087bea74e688a3f18c268d036f46d4fab04a8edb6, matching API and upload log; all 49 entries CRC pass. Actual 52-line native log inspected. [Structured receipt and native observations](GROOVE-G03.2b-hosted-receipt.json) preserved on main. Artifact scheduled expiration 2026-12-28; selected log and receipt are durable repository evidence, not a byte-for-byte archive replacement.

Runtime qualification PASS_SCOPED_CLI, 58 resolved classpath entries, exact modern binary receipt 40844507 bytes SHA256 faf6e67488dacb7b553c7b2ea49a4d3f02d5cba3617d78de90bd66a9c940b152. Actual binary ZIP not independently downloaded/rehashed in this review. Runtime java-version.log records Temurin 21.0.13.1+2-LTS; runner image 20261129.29.1. Eight historical pin, seven modern classpath and five fixture tests passed (20/20). Java compiler exit 0 and empty compiler log, native exit 0. 33 unique cases, 254 assertions, 7 actual rule applications, exact expected 7, below cap 200. Limits unchanged: 180s native, 1024MiB heap, 15min job.

## 2. Native results by denominator

| Group | Cases | Result |
|---|---:|---|
| Property repair and effective configuration | 17 | 17/17 |
| Number dispenser | 1 | 1/1 |
| GXL simple/multi roundtrip | 2 | 2/2 |
| Universal-condition edge-bundle maps | 6 | 6/6 |
| Independent single-rule grammar transformations | 7 | 7/7 |

All cases matched frozen predictions; no threshold or denominator change. Native property repair confirmed old 3.6 absent semantics -> SPO_SIMPLE, stored IDs true; current 3.12 absent semantics -> SPO_MULTI, stored IDs false. Legacy none/SPO/DPO, stale parallelEdges and explicit old DPO controls pass. Regex true -> SLOPPY, false/banana -> FAITHFUL; rule delta precedence yielded alpha=ADD,beta=REMOVE,sub.rule=REMOVE. DPO effective dangling remains true even with false input; SPO-simple and SPO-multi follow stored false/true. These latter cases qualify effective flags, not independent exhaustive DPO dangling behavior.

| Rule edges | Host edges | Noninjective observed | Injective observed |
|---:|---:|---:|---:|
| 2 | 1 | 1 | 0 |
| 2 | 2 | 4 | 2 |
| 2 | 3 | 9 | 6 |

Native matching confirms n^k and falling-factorial predictions for these six controlled cases. Probe asserts distinct edge-image assignments, actual endpoint mappings and injective image cardinality, rather than only counts. Universal-condition proof matching is not a GTS transition census.

| Fixture | Predicted | Observed |
|---|---:|---:|
| overlap-spo | 1 | 1 |
| overlap-dpo | 0 | 0 |
| overlap-dpo-positive | 2 | 2 |
| regex-faithful | 0 | 0 |
| regex-sloppy | 1 | 1 |
| regex-faithful-positive | 2 | 2 |
| regex-spo | 1 | 1 |

All seven admitted applications pass node retention, one-edge deletion, no unexpected added edges and source immutability. In reader/eraser overlap, native SPO-multi maps the deleted and preserved rule edges to the same host edge, which is erased; DPO rejects that case but admits two distinct-anchor matches on the positive two-disjoint-edge host. Faithful DPO rejects the sole eraser-dependent a+ witness and admits two proofs on the two-parallel-edge host, where another witness survives. Sloppy DPO and SPO-simple path-test cases admit the sole-edge erasure. These are bounded fixture results, not general categorical proof or universal correctness.

## 3. Findings disposition

G03.2-L01 unchanged: VERIFIED_SCOPED_NATIVE_SEMANTIC_DIVERGENCE from G03.2a. No original grammar migration required for execution.

G03.2-L02 upgraded to VERIFIED_SCOPED_NATIVE_PROPERTY_REPAIR_NONIDEMPOTENCE. Exact diagnostic: explicit-old-default stored=null effective=SPO_SIMPLE; repeated-repair first=SPO_MULTI second=SPO_SIMPLE. Old explicit SPO-multi default is canonicalized away; first legacy translation drops parallelEdges=SPO without version upgrade; repeated repair then pins old simple mode. This is a counterexample at the tested property API, not proof the normal loader repairs a bundle twice or a demonstrated file-save/reload bug. Do not repair canonicalized properties as raw provenance. Preserve exact original bytes, key presence, version, effective profile, and migration history. Explicitly version a separate derived artifact and revalidate the effective profile if migration is later required.

G03.2-L03 upgraded to VERIFIED_SCOPED_NATIVE_NUMBER_DISPENSER_BEHAVIOR: suffix collision, fresh sequential numbering after static toggle, existing dispenser unchanged. Static global setting and collision are verified only at dispenser API level; simultaneous grammar loads, GXL loader collision handling and graph identity uniqueness are not qualified. Future adapter must distinguish semantic ID, graph-local node number, serialized identifier, morphism image and repository-persistent identity; process isolation until concurrency safety is tested.

G03.2-L04 remains SOURCE_DERIVED_OPEN: actual named/legacy exploration fallback not natively tested by this campaign. G03.3 must record requested and effective exploration, reject silent fallback, and check open/error counts and completion rather than infer from status.

New G03.2-L05, VERIFIED_EVIDENCE_REPRESENTATION_LIMITATION: the two regex-faithful-positive WITNESS lines have identical textual maps and target edge lists even though two native proofs are reported and both applications pass. Native edge toString does not distinguish the parallel edge identities in this log. Bundle mapping identities are checked inside the probe but individual maps are not emitted. This is not a demonstrated matching bug or duplicated proof; it means the persisted text cannot independently discriminate those parallel-edge images. Broader morphism qualification must serialize edge IDs/numbers with endpoint/type/label, source/target-local identity scope, rule element identity, and match/morphism/comatch image, and compare support separately from occurrence multiset. No retroactive relaxation of any original predicate.

## 4. Independent evidence examination

Local Python standard-library review of downloaded artifact, independent of generator and native Java projection. Parsed receipt and native log; all 33 unique CASE records equal receipt case_results; seven WITNESS occurrences agree with positive-case census. Original 28-file before inventory exactly equals corresponding after entries; recomputed bytes/SHA256 for every embedded fixture file, 28/28. After inventory has exactly two additional files simple.gxl and multi.gxl, both rehashed and matched receipt. Parsed all 21 GXL fixture documents, verified unique node IDs and valid edge endpoints, exact seven start carrier counts and expanded mult=n:a cardinality, rule label multiset (del:a plus reader a or composite a+), and profile settings. Compared all seven expected match counts with receipt. Independently parsed two native GXL exports: two nodes each, equal endpoint/label triples, simple edgeids=false with one edge/no identity, multi edgeids=true with two distinct edge IDs e0/e1. These checks verify persisted fixture structure, native receipt/log agreement and serialized representation; not independent JVM reexecution or reconstruction of individual edge-level matches. No new standalone verifier committed; checks executed locally for this review. No upstream JUnit suite executed.

## 5. Gate and next work

G03.2b closes as bounded compatibility discriminators, not full migration qualification. G03.2a unchanged original profile remains the only target for G03.3 leader-election correspondence. No additional on-disk migration needed. Broader DPO node-erasure/dangling variants, concurrent grammar loads, actual store migration/save/reload, exploration fallback, complete edge identity/morphism and nested quantifier obligations remain open, as do source-to-binary reproducible build and temporal regressions. None is claimed qualified by this run.

Next G03.3.1: independent rule-by-rule reference derivation for exact original modern SPO-simple profile; model live process subset, next relation (including rewired/self-loop cases), leader/follower flags, message carrier independent of live origin, holder relation and counter independent of live population. Establish closed representation and inductive invariants, check degenerate aliases and terminal cases. Freeze exact independently calculated reachable graph projections, rule-labelled support, multiplicities and property valuations before native full exploration. Historical 240-state/806-arc result and earlier conditional 1020/1080 references not imported as a modern oracle. G03.3.2 then native closure and exact comparison; temporal qualification follows G03.4. No new workflow or implementation for G03.3 in this closure review. No official MDP OI allocation, no MDP resumption.
