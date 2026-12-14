# G03.2a-C01 — Modern manifest classpath admission correction

2026-12-14 | Separate GROOVE supplemental research on main, MDP-HOLD-001 unchanged. Disposition CORRECTION_IMPLEMENTED_AWAITING_NATIVE_VALIDATION. Original G03.2a protocol remains frozen; this is a corrective addendum, not an accepted native semantics result.

## 1. Failed run identity and evidence

[Run 49304306367 / job 151704553212](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49304306367/job/151704553212), attempt 1, workflow_dispatch on main, dispatched SHA 7c97d9c9677d8818c919733419b1af4b4f500429. Completed failure at step 7; checkout, Java setup, 8 historical pin tests, Python compilation and evidence upload passed. Comparison with protocol commit a9bee6e6d6e3201d6e88844d2cb37a5c2bda4432: two intervening commits, nine generated branch-graphify-results files only. Dispatched Java probe 94535614c4fb67da239dd89d60f3f6d6d94c6cff, Python harness bf2cb96f3d06eeb547a38ab7833695213d8697ef, workflow 11007f8c77a75851f8ad0bceee980321a78af456, historical pin tests 2163e9a6dd588df9763db2852d1dae5f8decce5c match prior pins.

Complete 624-line job log read. Artifact [16759749486](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49304306367/artifacts/16759749486) downloaded, 19483 bytes, independently computed SHA-256 4d937fec8fd960bec25878124b9bc499263ab67ac57006e6747c8cd4682afe18 equals API and upload log. All 16 ZIP entries passed CRC check. Inspected admission-receipt.json, original-system.properties, runtime/receipt.json, runtime/Generator-manifest.txt and runtime/jar-inventory.json. No javac.log or native-admission.log exists in that ZIP. Artifact verified as a byte-preserved evidence object; the executable archive itself was not downloaded to the review container.

| Evidence | Observation |
|---|---|
| Runner | Ubuntu24 image 20261129.29.1; Temurin 21.0.13+2 |
| Modern ZIP | 40844507 bytes; SHA256 faf6e67488dacb7b553c7b2ea49a4d3f02d5cba3617d78de90bd66a9c940b152 accepted |
| Original grammar ZIP | 8139 bytes; SHA256 a2a1f146c3d689001d96f02acd9fa468658520a2a6ca57e754bd331b3ec5ce71 accepted |
| Grammar inventory | exact expected input inventory passed; original system.properties remains grammarVersion=3.6, startGraph=start-4, checkDangling=true |
| CLI requalification | PASS_SCOPED_CLI; 72 ZIP entries, 63 inventoried JARs, both CLI exits 0 and expected tokens true, no missing manifest paths |
| Probe manifest | 58 resolved dependency paths, in order, fingerprinted |
| Final admission receipt | FAILED_COMPILE, stage COMPILE, error "core JAR absent in manifest classpath" |
| Java/native execution | not reached; no compiler or native exit recorded |

## 2. Causal analysis

Modern distribution manifest starts with Class-Path: ../lib/groove-8.0.0.jar. Recorded core JAR path lib/groove-8.0.0.jar, 6202713 bytes, SHA256 6b3b71e2973956b972a93aa061448fefbb72cd4d303349ca05bea737252d75b9 in both recorded JAR inventory and probe_classpath. Harness erroneously tested bin/groove-8_0_0.jar, a historical-style layout inferred from the old ZIP name. All 58 manifest path entries had passed the path/existence admission before this extra assertion failed. COMPILE was set prematurely before manifest admission, giving an ambiguous failure stage. This is a local probe integration defect, not Java compilation error, upstream semantic defect, dependency omission, or original grammar incompatibility. No G03.2-L01 native discriminator ran; no claim about modern deletion counts yet.

## 3. Correction

New modern_classpath.py resolves ordered Generator manifest entries against bin/, checks nonempty, root containment and file existence, rejects duplicate resolved paths, and requires exact lib/groove-8.0.0.jar membership. No wildcard, guessed path, classpath fallback, JAR replacement, dependency injection or relaxed archive pin. Harness uses helper, sets CLASSPATH_ADMISSION before resolving and COMPILE only after classpath admission, records javac_exit and prints compiler diagnostics on nonzero compiler return. Existing Java probe, grammar input pins, runtime qualification, semantic predictions and native budgets unchanged (180s/1024MiB/200 applications, 15min job). No production files or stage1 changes.

New test_modern_classpath.py executes 7 offline cases: exact modern path and dependency order; historical-style path rejected; existing but unlisted core rejected; missing dependency rejected; outside-root dependency rejected; duplicate resolved entry rejected; empty manifest rejected. All 7 passed locally (0.011s); both files Python-compiled successfully. Their exact locally tested Git blob identities are modern_classpath.py fa800a29685310dd7692d71aea2f4e7bd1e20b65 and test_modern_classpath.py 1f33d9e5ba314e5c8f325bdd55313456a153e3f0, verified by repository readback. Additionally replayed actual artifact Generator manifest over a synthetic filesystem with all 58 paths from failed-run receipt; new helper returned exactly 58 paths in receipt order. Synthetic files do not establish JVM linkage or actual JAR contents. Historical pin tests preserved; new regression suite wired before native admission. Existing full harness has not been executed in local review, and modified workflow has not yet been dispatched. Corrected harness blob 3617cdb3719e5deed637bc01299f2ace7d599e40, workflow 979989a55177ef93014d12e9f63f7d6392668def.

## 4. Next gate

Dispatch [same manual workflow](https://github.com/snoopdock/Finite_element_analysis_project/actions/workflows/groove_modern_grammar_admission.yml) on current main, no inputs, NEW run rather than retry old commit. Expect both archive pins, 8 historical and 7 new classpath tests, Python compile, classpath admission, actual javac compilation and native diagnostic. If compilation fails, preserve javac log; if grammar or semantic hypothesis fails, preserve native log and receipt without forcing expected counts. A successful C01 classpath gate alone cannot close G03.2a. G03.2b and G03.3 remain pending. No new official MDP OI allocation.
