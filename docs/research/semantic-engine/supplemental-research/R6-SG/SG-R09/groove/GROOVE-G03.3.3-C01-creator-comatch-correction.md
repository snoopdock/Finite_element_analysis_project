# G03.3.3-C01 — Creator-comatch API failure and evidence-preserving correction

2026-12-14 | Separate owner-authorized GROOVE research on main under MDP-HOLD-001. Disposition CORRECTION_IMPLEMENTED_AWAITING_HOSTED_REVALIDATION. Original run remains FAILED_EXPORT_INTEGRITY; do not promote this partial native census to exact mathematical correspondence.

## 1. Failed evidence and scope

[Run 49340935689 / job 151835705830](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49340935689/job/151835705830), attempt 1, main, dispatched SHA 47dbbee707888cb552e459230422701df079d3ae. Two intervening commits from 9725ee9d722092ad7310385a1fb43aa133d5b355 affect only eight generated branch-graphify-results files. All five G03.3.3 implementation and workflow blobs matched their frozen pins at dispatched SHA. Complete 786-line job log retrieved. Artifact [16784087033](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49340935689/artifacts/16784087033), 71188 bytes SHA256 5c10dce9f8ebb1509129867805c2a48651af6854045acdbdc140847e164a9398 independently rehashed, 25 ZIP entries CRC pass. Full artifact scheduled expiration 2026-12-28; [failed receipt and independently examined listener census](GROOVE-G03.3.3-C01-failed-native-receipt.json) preserved in repository, including stack traces and component fingerprints, not a byte-for-byte substitute for full artifact. Runtime PASS_SCOPED_CLI; Java 21.0.13.1. All 8 pin + 7 classpath + 10 evidence tests passed, javac_exit=0. Original 15-file before/after inventories equal; actual input pins verified hosted, not independently rehashed binary/grammar archives here.

Replay exit 1, bounded exit 0, full BFS/export exit 1, verification exit 1. Bounded native run STOP false false 8 8 0 9 8 9 8: eight open states, nine discovered states, eight transition events; BOUNDED_REJECTED 8. Full native run STOP false false 0 0 0 1081 5406 1081 5406, result collector 33 states. The native engine actually finished exploration; later evidence export stopped at first create-msg direct proof on initial state. No BFS_END or G03.3.3_NATIVE_CLOSED marker, independent export verifier correctly rejects. Only one state graph and one direct proof target serialized in the complete-mode log. No full control/graph/proof census.

## 2. Independently recovered native observations

Local Python standard-library examination of complete 6606-line builtin-bfs.log, 638-line replay log and 47-line bounded log. All 1081 discovery IDs unique; all 5406 listener event IDs unique and all endpoints in discovered ID set. Traversal of observed BINARY relation from initial state 0 reaches all 1081 IDs. 33 IDs without outgoing BINARY events, of which 32 have hasLeader FLAG; sole remaining ID 169. ID 169 is not independently projected to the empty host graph from this partial full-mode export. No FLAG nonself events. Native listener census:

| Rule | Occurrences | Distinct (source ID, rule, target ID) support |
|---|---:|---:|
| create-msg | 1108 | 1108 |
| del-proc | 850 | 850 |
| forward | 1208 | 1196 |
| discard | 501 | 501 |
| leader | 149 | 149 |
| hasLeader | 540 | 540 |
| hasMsg | 1050 | 1050 |
| first-proc / discard2 / twoLeaders | 0 | 0 |
| BINARY total | 3816 | 3804 |
| FLAG total | 1590 | 1590 |
| Combined | 5406 | 5394 |

34 BINARY self-loop occurrences, 22 distinct self-loop support. Combined support multiplicity histogram 5384 of multiplicity 1, eight of 2, two of 3; subtract 1590 unit FLAG support gives exactly frozen transformer histogram. Every reported scalar denominator agrees with G03.3.2. This is native event/ID census agreement only: neither native state IDs nor counts establish a bijection with reference keys, individual binding correspondence, exact reachability/support isomorphism, direct proof counts or complete morphisms.

Replay completed deletion P2, P3, P4, P1 with raw/admitted/direct proof counts 4/4/4, 3/3/3, 2/2/2, 1/1/1. Last raw pattern maps all three Proc rule nodes to host node 5, both next requirements to edge 24. Exact native target two nodes (Counter 0 and int value 6=4), one count edge 17, type constraints clear, no enabled transformer or property matches. DISCRIMINATOR singleton-deletion PASS. G03.3-L01 upgraded to VERIFIED_SCOPED_NATIVE_SINGLETON_ERASURE; this direct original-grammar trace proves empty carrier reachable under tested native direct applications. G03.3-L02 self-forwarding and self-election replay remain incomplete, although listener census independently verifies 34 forward self-transitions by GTS ID; exact bindings still pending. G03.3-L04 multiplicity histogram agrees at native event/support census level, not exact binding correspondence.

## 3. Root cause and research-local finding G03.3-L05

Both modes fail with NullPointerException: Cannot load from object array because "addedNodes" is null; RuleApplication.collectComatch line 771 -> computeComatch line 743 -> getComatch line 727 -> ModernBfs.application line 96. Replay first create-msg attempt alias-create1-11 and full-mode proof 1 at state 0. Target graph and surviving morphism had already been generated and serialized.

Pinned upstream source nl-utwente-groove/code 77cf7e7b46933bba7a14f1ddb00babd8e86df414, transform/RuleApplication.java blob 2a2745d8b8c5992f05614799ca11bf2b87c63601 lines 100–127, 154–158, 197–206, 440–467, 724–772. Constructor permits null predefined addedNodes, stores final field; lazy computeEffect creates RuleEffect and records event when field null; getAddedNodes reads only constructor field, never lazy record. collectComatch directly dereferences that array for creator nodes. RuleEffect.java fc3dfa8c4fef77cead7ec92428d32d85dca73ccf has actual created-node record, but effect is private in RuleApplication. Native target generation succeeds while comatch extraction on fresh creator application fails. Reconstructed-application constructor accepts original event, source, target and explicit creator-node array. RuleTransition.getAddedNodes/createRuleApplication is another API route for retained transitions but would couple our direct proof evidence to GTS occurrence availability. Source and actual stack agree. G03.3-L05 VERIFIED_SCOPED_NATIVE_FRESH_CREATOR_COMATCH_FAILURE. Do not generalize to all applications or claim upstream fix. No library patch, reflection, exception suppression or generic creator order guess.

## 4. C01 correction

ModernBfs.java old d87b853e4f3c04bed45c7a578cf28b1b66a9d874 -> 98387603000eeaa63626e0c51a52e4f84b71bae5, commit 3b3954ae9ce909cc30428de98169222a93ade9ac. Keep original actual target and native surviving morphism. For creator rules, require exact create-msg and exactly one creator, find exactly one new non-value object in actual target not in source; check same native creator type and Msg type. Construct RuleApplication using same event/source/target and this explicit single creator image. Verify identical source/target object references, equality of reconstructed and original node and edge morphism maps, exactly one creator image equal to actual created Msg. Call native getComatch on reconstructed witness; emit COMATCH_RECONSTRUCTION with rule and host node numbers. Noncreator path unchanged. Fail closed if any broader creator cardinality or identity condition fails. Native BFS scheduler, graph profile, original target generation, direct matching, grammar, reference files and all resource limits unchanged. This is a scoped evidence adapter correction, not a generic comatch algorithm; cannot infer coanchor order for multiple creators/merges.

inspect_modern_bfs.py 9b40665be909a59870c8aef5b6a8158c7870e6c3, commit e409239508269fa96799b38add3f5ec6123eee31: require exactly one reconstruction record per direct create-msg proof, unique new native target object of Msg type and matching creator comatch row. Existing scope and cardinality predicates retained. test_inspect_modern_bfs.py 4dd382be7c36a162580a9558eced65a3e9a253a4, commit 6c1e67254c4d507afc18da379c56e7ffeefb107e: three additional corruption controls missing reconstruction, wrong creator image, wrong creator key. Exact local files git hash-object verified before and after updates; py_compile succeeded; 13/13 local tests passed. These are parser tests, not native execution of reconstruction. C01 Java compile/runtime remains hosted-pending. Same workflow, same pin checks, now 28 offline tests total. 180s native timeout, 1024MiB heap, 15min job, caps unchanged. No reduction of witness or closure requirements. No source-to-binary rebuild.

## 5. Next action

New manual dispatch of [GROOVE - G03.3.3 Modern Native Closure](https://github.com/snoopdock/Finite_element_analysis_project/actions/workflows/groove_modern_native_closure.yml) on main, no inputs. Do not rerun original SHA. Require all original discriminators, bounded rejection, complete native closure/export and strengthened verifier, original grammar inventories unchanged. Preserve any subsequent discrepancy, and only then G03.3.4 exact reference comparison. No G03.4 temporal qualification or production/MDP resumption; no stage1 changes or official OI allocation.
