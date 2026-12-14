# G03.2a — Unchanged historical grammar: modern differential admission protocol

2026-12-14 | Separate GROOVE supplemental research on main under MDP-HOLD-001. Status IMPLEMENTED_AWAITING_NATIVE_VALIDATION. G03.1 predecessor 91048ef84402b83b39c713d41edb0e3917f303b7. No changes to stage1, historical evidence, or original grammar.

## 1. New source finding G03.2-L01 — attributed dangling condition changed

Historical stable 5.7.0 G02.2 native evidence (GROOVE-G02.2-hosted-qualification-result.md, blob b38f086e4ed5e520756f24b9df23b653c4ce37b5) establishes that unmatched nr attribute edges blocked del-proc and discard2. The historical 240-state relation relied on this invariant. Fresh upstream source at 77cf7e7b46933bba7a14f1ddb00babd8e86df414, src/main/java/nl/utwente/groove/match/Prover.java blob 5d7365e7a32682398ddd637c7e7d7d568dee42ee, lines238–273, filters out edges whose target is ValueNode in satisfiesDangling. Its matcher removes mapped non-value-target edges from the remaining set. This changes the source-level dangling predicate relative to historical observed behavior. It does not by itself establish the native rule admission or GTS outcome. No upstream defect claim: it may be an intentional semantics change. Strict dangling remains enabled; do not turn it off to force results.

Frozen historical and source-derived modern discriminators (counts of admitted matches; modern values are hypotheses until native execution):

| Case | Raw prediction | Historical admitted | Modern predicted | Expected obstruction |
|---|---:|---:|---:|---|
| initial del-proc | 4 | 0 | 4 | unmatched nr excluded |
| held message 2 del-proc | 4 | 0 | 3 | holder additionally has non-value edge |
| synthetic two-process ring del-proc | 2 | 0 | 2 | endpoint alias; unmatched nr excluded |
| synthetic discard2 | 1 | 0 | 1 | unmatched nr excluded |

Initial GTS prediction: 4 creation + 4 deletion matches, versus 4 creation matches historically. If verified, the historical carrier with four permanent Proc IDs is not closed under the modern initial relation. Do not equate G01's 1020/1080 conditional model with modern native GTS without exhaustive correspondence. If a hypothesis fails, preserve exact result and investigate; do not rewrite expectations merely for a green run.

## 2. Native implementation and acceptance scope

[ModernAdmission.java](ModernAdmission.java) derived from pinned historical probe ff4188265ce8bc09a023ce3995c25272c77fa346, not an edit to it. Namespace and API reconciled against pinned modern io/Groove.java (e1ca7d3e5ac4f82908794618638539c63589d42f), util/QualName.java (b08080e0a1d6d9636e761d20246ad0d7d47dc4c3), match/Prover.java, match/Proof.java (ba231df4307bc5ef4f8be9aa95adc4fd6562090e), transform/Record.java (c6e8002e52b2fa6def104279bd7cb93448b86344), transform/RuleApplication.java (2a2745d8b8c5992f05614799ca11bf2b87c63601), grammar/GrammarProperties.java (20a55f1f8732c68740ed7d045261e81ba9c06a2d), lts/GraphState.java (983c828fde143e7da8eb6b5d6d1e70741b688508), lts/Phase.java (e04d42d3964a1226607d2005c963825e3d8ee484), and other directly inspected signatures. Java compilation not yet executed against the actual distribution. Use actual GTS start carrier and configured algebra for direct proof enumeration; log resource algebra separately. No forced symbolic historical C03 failure replay in this gate; modern algebra boundary is independently tested on executable hosts, not assumed equal to historical TERM behavior.

Check parser, start-4/type selection, eleven resources and exact ten enabled rules, property roles, type carrier, SPO-simple, stored IDs, injectivity, dangling, algebra and isomorphism. Log grammar version, matchBound, regexp discipline and exploration configuration. Check exact projected initial graph, global same-number NAC before and after forward, complete creation census, positive forwarding/discard/election traces, property match counts, raw vs admitted dangling maps, unmatched edges and alias classification. Check exact predicted target projections for deletion in original/held/synthetic ring and discard2 fixture. Compare actual initial GTS rule-labelled support AND multiplicity with expected creation and deletion results. Dump raw graphs of direct and GTS targets and direct rule witness/morphism; verify raw source snapshots before/after direct applications. These are bounded tests, not complete graph-state exploration, full morphism verification, general proof enumeration or native temporal qualification. Synthetic fixture construction is not a reachability proof.

[admit_modern.py](admit_modern.py) adapted from historical harness 149de2b439d7317461b5f5dde22b9d38d8d1b30e. Pin exact 8.0.0 ZIP 40844507 bytes SHA256 faf6e67488dacb7b553c7b2ea49a4d3f02d5cba3617d78de90bd66a9c940b152 via frozen qualify.py. Pin original 8139-byte grammar SHA256 a2a1f146c3d689001d96f02acd9fa468658520a2a6ca57e754bd331b3ec5ce71 with G01 independent record; exact inventory, safe ZIP paths/CRC, runtime requalification, manifest classpath identity (no missing or outside-root paths), bounded javac/java. Original grammar properties and before/after inventory retained; no implicit save or migration in harness. Process 180s, heap 1024 MiB, 200 native applications, 15-minute hosted job. No timeout or budget increase. Local exact-archive options are for reproducibility only; hosted workflow downloads the exact pinned distributions. No alternate binary or grammar fallback in modern workflow.

Passing status PASS_SCOPED_MODERN_DIFFERENTIAL_ADMISSION means that the exact source-derived differential prediction and retained common behavior passed the bounded probe, **not** historical semantic equivalence. A separate historical_correspondence field explicitly states DIVERGENT_INITIAL_TRANSFORMER_RELATION for this successful prediction. Compilation, acquisition, syntax, unexpected behavior or receipt failures are non-passing; no inferred native result. Only after inspecting actual logs and artifact can G03.2a be closed. If unchanged grammar is rejected, retain failure before considering an independently hashed migration. G03.2b will address the disposition and whether any explicit migration or additional semantic fixtures are needed; G03.3 needs a new independent reference if the reachable carrier changes.

## 3. Dispatch and evidence

[GROOVE - G03.2a Modern Grammar Differential Admission](https://github.com/snoopdock/Finite_element_analysis_project/actions/workflows/groove_modern_grammar_admission.yml), main, no inputs. Manual dispatch only; read-only contents, pinned actions reused from successful historical workflow, no persisted credentials; Java 21 major (exact patch recorded), Ubuntu24.04, artifact always attempted, 14 days. Setup failure may prevent a receipt. Run exact committed workflow, inspect job and evidence artifact, including native failure if any.

Read back files and executed fifteen targeted V8 source/configuration checks (manual trigger, main restriction, permissions, Java/job cap, native bounds, archive pins, grammar inventories, raw/valid distinction, projected multiplicity, GTS census, raw immutability, receipt closure, upload and paths). All passed; these are static text checks, not YAML parser validation, Python or Java compilation, or native execution. Four discriminator predictions independently calculated from the source exclusion and expected unmatched structural edges. Existing eight historical pin regressions and Python compilation configured in workflow, not rerun here. Local Java21 exists but GitHub download failed DNS, actual modern binary not available in current container. No new native run, no native pass claimed. No official MDP OI allocation.

Exact implementation blob pins read back:
- ModernAdmission.java 94535614c4fb67da239dd89d60f3f6d6d94c6cff
- admit_modern.py bf2cb96f3d06eeb547a38ab7833695213d8697ef
- workflow 11007f8c77a75851f8ad0bceee980321a78af456
- unchanged qualify.py f514688d8f33ddaa8772d6cc5ed96e2445980539
- unchanged test_admission_pins.py 2163e9a6dd588df9763db2852d1dae5f8decce5c
