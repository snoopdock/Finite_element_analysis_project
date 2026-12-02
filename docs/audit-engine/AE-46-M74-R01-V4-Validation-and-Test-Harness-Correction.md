# AE-46 M74-R01 — Protocol v4 repository-scale success and test-harness correction

2026-12-02. Evidence source `3d8a2acd5ae669c8e79bf5ddff5575b413277f00`. **M7.4 full-source native computation and bounded memory qualification PASS on v4; G3.0.4 and E85/E88 remain incomplete because of a test-double defect.** Correct the harness and repeat exact-source acceptance before closing M74-R01 or starting F1b.

## 1. Manual run and evidence verification

[Run 46817057166](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46817057166), job 143241218052, attempt 1, source `3d8a2acd5ae669c8e79bf5ddff5575b413277f00`, central engine `55bdd0aa9950d811282880dd34dd441e46e1589d`, G3.0.4, Python 3.11.18. Independent engine 53/53 passed. Targeted: 236 passed, one failed, zero skipped/errors, 237 collected (23.344 s); regression not requested. Evidence integrity and failed outcome verified, CAS bundle published, provenance catalog publication correctly refused because the verification outcome is failed. No catalog or validation-engine defect inferred.

Downloaded artifact 15574031852, 324945 bytes, independently recomputed SHA-256 `d14a7fccbad8b01b2adb05ff2d2699a27187ca8477df129df687d5f29c266fea`. Report digest `0b023a222b63e88006e11fd4d5a9941224abb3d124bbf544c4cbc8abaf911646`, targeted XML digest `1f5fdaf159bfd081ca4c8866b8473158ea37e4c950fe396c8c43364489b1c1b7`, receipt digest `9688f6cfce36e5f8cb01d81ecced7dd6d2cd6748c721974a7491f97414033a27`, CAS bundle digest `87adcab63b311890af87252fc7d2a29075083037af536eb693326b521152ba03` (1631280 bytes). Recomputed report and receipt sidecars; checked three report-listed file hashes and lengths, inner bundle hash/length, all five overlapping inner and outer evidence files byte-identical. JUnit confirms sole failure in `test_worker_rejects_partial_or_invalid_snapshot_and_terminates[early_audit-worker_not_initialized]`.

## 2. Cause of manual and E85 failure

The v4 test stub wraps the worker's _handle, retrieves state["_GRAPH"] and asserts len(graph.lookups) == 3 before calling the real handler for audit requests. In the deliberate early-audit case, _GRAPH is None because the snapshot is still unsealed. The stub raises AttributeError ("'NoneType' object has no attribute 'lookups'"), masking the expected actual worker rejection "worker_not_initialized". This is an introduced instrumentation defect, not evidence that the worker accepted an unsealed snapshot. The production _handle still rejects read operations while _GRAPH is None.

[E85/E88 46816353462](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46816353462) four other native jobs passed; SNAP job 143238842098 failed its initial adapter/protocol step (32 passed, one failed), so the new six-group native read experiment, real Docker lifecycle and downstream native qualification steps did not run in that job. Native artifact upload also failed because required outputs were not produced; aggregate gate correctly failed. Do not claim six-group results.

Correction: guard the stub's post-seal instrumentation and mutation injection with state["_GRAPH"] is not None; all unsealed requests reach the original handler unchanged. Preserve exact early-audit expected code, terminal/no later response assertion, all three-name-lookup checks on sealed audits, corruption tests, and all production code. No skip, xfail, changed exception expectation or acceptance threshold. Add the two SNAP protocol test paths to M7.4 push selectors so this harness correction triggers a fresh exact-source full repository qualification even though production code is unchanged. No gate/timeout/runner changes.

## 3. Successful M7.4 v4

[M7.4 46816353376](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46816353376), resolver job 143238841608 checks exact SHA `3d8a2acd5ae669c8e79bf5ddff5575b413277f00`; all five backend jobs and final gate 143244930283 passed. Job logs examined for all five. SNAP job 143238945909 passed 46 selected targeted cases (158 skips) and one selected full-repository test (four other-backend skips), 568.82 s for the latter; strict selected-case JUnit gate passed. Other backend jobs: NetworkX 143238945947, graph-tool 143238946004, SciPy 143238946052, igraph 143238945989 each 44 targeted pass/160 skip and one full-source pass/four skip. Totals 227 passing test execution instances, 818 skips, zero failures/errors; not counts of unique tests. All five logs report same 2349 indexed source files, 14305 nodes, 52359 edge occurrences, dependency chain analysis.acquisition_adapter -> research.evidence -> research.article_sectioner, 61 incomplete impact candidates, 19 attempted traversal queries each (95 total). Test contract requires native operations, all successful attempted queries, reference parity, unchanged graph and source files, explicit incomplete impact semantics; does not establish complete impact closure, runtime execution or approval.

Downloaded selected SNAP artifact 15573657847, recomputed ZIP SHA-256 `4ff449407250eb37470ea4a8d3472f3ecda3645ae8bf18d952bb0330d1033fd1`. Both JUnit reports examined: 204 targeted instances (46 passed, 158 skipped), 5 full-source instances (1 passed, 4 skipped), no failures/errors; selected test named test_m74_full_repository_source_derived_task_campaign[snap] explicitly not skipped. Other four native ZIPs not independently rehashed in this review; their job logs and outcomes checked.

## 4. Measured memory and transport qualification

| Quantity | Value |
|---|---:|
| Canonical record payload bytes | 28317741 |
| Payload SHA-256 | 99d54294b8e6fe8c63b49975a82699dcae15d2695ad875c8d85e81646e50cb70 |
| Equivalent old single init frame bytes | 28384564 |
| Largest individual record bytes | 902 |
| Initialization batches | 66 |
| Maximum request frame bytes | 652784 |
| Maximum response frame bytes | 652730 |
| Maximum response stream bytes | 29586615 |
| Response pages (cumulative) | 2868 |
| Seal peak process RSS bytes | 117673984 |
| Seal cgroup current bytes | 97095680 |
| Completed native audits | 39 = 1 + 2*19 |
| Audit 3 peak RSS bytes | 128159744 |
| Final peak process RSS bytes | 128192512 |
| Maximum sampled audit cgroup current bytes | 105426944 |
| Maximum sampled audit cgroup peak bytes | 106885120 |
| Final cgroup current bytes | 105205760 |
| Audit 3 anonymous RSS KiB | 100936 |
| Maximum post-warmup anonymous RSS KiB | 101196 |
| Post-warmup anonymous RSS growth KiB | 260 |
| Allowed drift KiB | 16384 |
| Existing memory guard bytes | 402653184 |
| Existing container ceiling bytes | 536870912 |

All 39 audits completed. Peak RSS ~122.25 MiB, ~31.84% of guard. Audit 3 -> 39 high-water increase 32768 bytes; anonymous retention measured as max minus audit-3 anchor 260 KiB (~1.59% of 16 MiB finite campaign allowance). 39 audits x 66664 graph records = 2599896 record examinations; 39 x (14305 + 2*52359) = 4641897 indexed native attribute reads implied by actual worker implementation, excluding probe and local adjacency. Earlier v2/v3 ~29.5/~13.6 MiB peak-RSS growth per audit on closely sized but distinct source snapshots. v4 stable to tested tolerance; no universal indefinite stability or exact isolation of all allocation sites. No ceiling increase, reduced native checks, fallback or selected workload skip. OOM counters zero in reported audit boundary samples; final metrics response lacks detailed counters. No claim about total orchestrator/runner memory or comparative backend speed.

## 5. Research reconciliation and remaining scope

Prior controlled experiment isolates same anonymous growth for named integer/string getters and stable Python control. Source investigation of SNAP Python SWIG typemaps at upstream revision d53c51b0a26aa7e3e7400b014cdf728948fde80a, [snap_types.i lines 174–208](https://github.com/snap-stanford/snap-python/blob/d53c51b0a26aa7e3e7400b014cdf728948fde80a/swig/snap_types.i#L174-L208), and native [TStr/TRStr ownership at SNAP revision 6924a035aabd1ce0a547b94e995e142f29eb5040](https://github.com/snap-stanford/snap/blob/6924a035aabd1ce0a547b94e995e142f29eb5040/glib-core/dt.h#L346-L435) identified possible allocation/deallocation and temporary Python reference cleanup defects. The public source revision is not linked conclusively to the exact installed wheel. v4 result strongly supports avoiding repeated named attribute access as an operational intervention; it does not prove a specific upstream defect or repair that wheel. Preserve the expanded controlled experiment for the corrected E85 run. Future qualifications: longer-duration memory soak, workload/size bounds, supported-runtime or native C++ worker feasibility, actual host CPU/memory, incremental/cached verification policy; not part of this test-only correction.

## 6. Next gate

G3.0.4 exact 19 existing selectors, expected 237 cases; E85/E88 and M7.4 automatically triggered by test-path change. Record fresh outcomes, no premature closure. Production worker/host adapter and graph model/traversal source unchanged. Stage1 only, no main writes or local repository tests executed. F1b remains held until full acceptance reconciliation.
