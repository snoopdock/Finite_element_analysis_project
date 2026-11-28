# AE-45 — Representative pinned-case C3 budget stress

**Branch:** `stage1/section-uuids`  
**Latest test/case commit:** `516bf9511b5e2791bcee1aa79b19d1d65518e398`  
**Validation:** [AE-32D machine verification run 46160527847](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46160527847) — success  
**Companion source/graph workflow:** [run 46160527848](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46160527848) — pending at the time of this update  
**Status:** Six representative cases completed the deterministic fake-provider C3 path after evidence-preserving prompt compaction and a 1,024-token finalization safety margin. This establishes deterministic budget feasibility on the pinned pilot cases, not live-model readiness or diagnostic quality.

## 1. Test boundary

The stress test is `tests/semantic_audit/test_ae32d_c3_budget_stress.py`. It uses the existing pinned fixture checkouts already provisioned by the machine-verification workflow:

- provider-interface regression source: `afcb1cba064de6f3d680f6be3085a365c6687c7b`;
- branch-unbound, no-defect and ambiguous-provider source: `dd80be6e7a3e0a912beace92ce0fac446ea6ed61`;
- stale-dataflow and exception-swallow source: `c0d700c0a2599aabda8957f54e750a812ea2ef5d`.

For every case, the test attempts the real B graph audit, C1 request construction, C2 independent graph reconstruction and C3 retained-snapshot execution. C3 uses an in-process fake provider with the authorized Cloudflare model identity. It returns two deterministic evidence-tool actions and a final response assembled from the investigator's own manifest-bound evidence ledger.

No live provider is constructed, no credentials are read, and no network call is made. The fake final response exists to exercise the complete C3 protocol and resource accounting. It is not a model diagnosis, ground-truth adjudication or benchmark score.

## 2. Runtime candidate tested

| Limit | Value |
|---|---:|
| Model rounds | 5 |
| Tool calls | 12 |
| Normal completion tokens per call | 768 |
| Finalization completion tokens per call | 1,024 |
| Total reserved-token ceiling | 30,720 |
| Elapsed-time ceiling | 900 seconds |
| Estimated-cost ceiling | USD 0.50 |
| Finalization rounds reserved | 3 |

Finalization starts at round 3. The test consumes two evidence turns and one finalization turn. Two further finalization rounds remain protected, corresponding to 4,096 future-reserve tokens at the point the first final response is submitted.

## 3. Case results

| Case | Scope files | Scope bytes | Final prompt estimate | Projected reserved tokens | Remaining headroom |
|---|---:|---:|---:|---:|---:|
| Provider-interface mismatch | 5 | 1,148 | 5,092 | 27,307 | 3,413 |
| Branch-unbound control-flow | 3 | 1,117 | 8,936 | 29,631 | 1,089 |
| No-defect negative control | 3 | 995 | 9,026 | 29,617 | 1,103 |
| Ambiguous provider contract | 4 | 866 | 9,009 | 29,657 | 1,063 |
| Stale-value data flow | 3 | 869 | 9,020 | 29,565 | 1,155 |
| Swallowed exception | 3 | 898 | 8,955 | 29,503 | 1,217 |

All five C1-admitted cases completed with:

- C2 snapshot status `verified`;
- C3 diagnosis protocol status `completed`;
- exactly three fake-provider rounds;
- complete required-source coverage;
- complete required-context contract;
- complete graph follow-through;
- finalization-context fit;
- total projected reservation no greater than 30,720 tokens.

The finalization prompt serialized to approximately 38,203–39,752 characters. The actual reservation estimator uses the serialized prompt size, not the compact C1 problem statement alone.

## 4. C1 block preserved

The provider-interface case initially failed C1 because its declared scope used a prose instruction instead of concrete file paths. The case record was then revised without changing its pending ground-truth label or benchmark eligibility. Its declared scope now contains five fixture-relative paths: `main.py`, `pipeline/extractor.py`, `providers/adapter.py`, `providers/factory.py`, and `tests/checks.py`. The task statement carries the historical error as context and explicitly prohibits fixture execution. A first attempt using repository-prefixed paths failed the C3 scope-binding check; changing them to paths relative to `fixture_path` resolved that mismatch. The corrected case now passes C1, C2 and C3.

## 5. Interpretation before compaction

The initial candidate-profile run completed all five C1-admitted cases, but left only 87–521 tokens of cumulative headroom. That was too narrow to be a credible operating margin. The finalization context could fit its local target while the cumulative budget remained almost exhausted.

## 6. Evidence-preserving prompt compaction

The following changes were made in the investigator:

1. **Per-path source-reference candidate cap:** when a task has declared required source paths and no exact anchor-specific candidate set, finalization exposes at most three candidate IDs per required path. The candidate index remains round-robin across paths, and the complete evidence ledger remains intact.
2. **Summary compaction:** the initial repository summary now follows the selected finalization compaction variant's string/list limits instead of retaining a fixed larger minimum.
3. **Duplicate coverage removal:** `required_source_coverage` is no longer duplicated in the finalization evidence payload; it remains in the finalization notice, where the model still receives the full coverage state.
4. **Explicit cumulative safety margin:** finalization context selection reserves an additional **1,024 tokens** beyond the current response reservation and the remaining protected recovery rounds. If no evidence-preserving variant fits, the investigator fails closed.

Structural tests verify that every required source path remains represented in the finalization candidate index, the per-path cap is respected, and the full required-source coverage remains in the finalization notice.

## 7. Updated pinned-case results

All six C1-admitted cases were rerun through B, C1, C2 and the full three-turn C3 fake-provider lifecycle.

| Case | Projected reserved tokens | Remaining headroom |
|---|---:|---:|
| Branch-unbound control-flow | 29,631 | 1,089 |
| No-defect negative control | 29,617 | 1,103 |
| Ambiguous provider contract | 29,657 | 1,063 |
| Stale-value data flow | 29,565 | 1,155 |
| Swallowed exception | 29,503 | 1,217 |

All five cases completed with:

- C2 snapshot status `verified`;
- C3 status `completed`;
- two evidence turns and one finalization turn;
- complete required-source and required-context coverage;
- complete graph follow-through;
- finalization-context fit;
- at least 1,024 tokens of remaining cumulative headroom;
- the three-round recovery reserve and all hard ceilings unchanged.

The five original cases used finalization prompts of approximately 35,743–36,101 serialized characters. The provider-interface case used a 20,367-character finalization prompt and selected the most compact detail level because its scope and evidence ledger differed. Across all six cases, the finalization context selected detail levels 0, 12, 80 or 120 according to the case budget. The source-reference candidate index retained 5–12 candidates, covering every required path.

The minimum remaining headroom across all six cases was 1,063 tokens (the ambiguous-provider case); the provider-interface case retained 3,413 tokens. The 1,024-token margin is a deterministic reservation margin, not a claim that a live provider's tokenizer or hidden service accounting is exact. It is intended to reduce sensitivity to prompt-estimation error and small context growth.

## 8. Remaining restrictions and next work

The candidate profile is now **deterministically budget-feasible for the five admitted pinned cases**, with an explicit minimum headroom. It is still not approved for live dispatch. The tests use a fake provider whose final diagnosis is generated from the investigator's own ledger; they establish orchestration, citation binding and budget behavior, not semantic accuracy, model response reliability or real provider accounting.

The provider-interface regression now passes C1 with an explicit five-file scope and completes the fake-provider C3 budget path. Its ground-truth label remains `pending_adjudication`, and it remains ineligible for primary benchmark scoring. The scope revision did not alter its expected findings or adjudication status.

Next steps:

1. Expand the stress set to larger, multi-module cases with more declared source paths and larger graph/context results.
2. Test at least one finalization recovery/rejection round under the same safety margin.
3. Independently adjudicate candidate ground truth before using any output for benchmark scoring.
4. Obtain separate explicit operator authorization before any live C3 dispatch.

Do not increase the 30,720-token hard ceiling or remove protected recovery rounds to make a case fit. Live C3 remains prohibited pending the above work and separate explicit operator confirmation.
