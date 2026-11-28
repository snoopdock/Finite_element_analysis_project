# AE-45 — Representative pinned-case C3 budget stress

**Branch:** `stage1/section-uuids`  
**Latest code/test commit:** `4d489548f975d43c2c84fec8718152624c45e2af`  
**Validation:** [AE-32D machine verification run 46159844861](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46159844861) — success  
**Status:** Five representative cases completed the deterministic fake-provider C3 path after evidence-preserving prompt compaction and a 1,024-token finalization safety margin. This establishes deterministic budget feasibility on the pinned pilot cases, not live-model readiness or diagnostic quality.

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
| Branch-unbound control-flow | 3 | 1,117 | 9,938 | 30,633 | 87 |
| No-defect negative control | 3 | 995 | 9,863 | 30,454 | 266 |
| Ambiguous provider contract | 4 | 866 | 9,551 | 30,199 | 521 |
| Stale-value data flow | 3 | 869 | 9,861 | 30,406 | 314 |
| Swallowed exception | 3 | 898 | 9,921 | 30,469 | 251 |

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

The provider-interface regression did not enter C2 or C3. C1 returned:

`declared_scope_incomplete`

Its task scope identifies the consumer and adapter source files, then describes related tests and documented runtime behavior as a non-file instruction. The request preflight correctly refused to treat that description as a complete evidence scope. This case is recorded as C1-blocked, not as a budget failure. Its scope must be made concrete through a separately reviewed case-record change before it is included in a C3 budget run.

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

The same five C1-admitted cases were rerun through B, C1, C2 and the full three-turn C3 fake-provider lifecycle.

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

The finalization prompt was approximately 35,743–36,101 serialized characters. The finalization context selected different compaction detail levels (12, 80 or 120) according to the case budget. The source-reference candidate index retained 9–12 candidates, covering all three or four required paths.

The 1,024-token margin is a deterministic reservation margin, not a claim that a live provider's tokenizer or hidden service accounting is exact. It is intended to reduce sensitivity to prompt-estimation error and small context growth.

## 8. Remaining restrictions and next work

The candidate profile is now **deterministically budget-feasible for the five admitted pinned cases**, with an explicit minimum headroom. It is still not approved for live dispatch. The tests use a fake provider whose final diagnosis is generated from the investigator's own ledger; they establish orchestration, citation binding and budget behavior, not semantic accuracy, model response reliability or real provider accounting.

The provider-interface regression remains C1-blocked with `declared_scope_incomplete`. Do not bypass C1. Its task record needs a separately reviewed concrete evidence scope before it can join this stress set.

Next steps:

1. Expand the stress set to larger, multi-module cases with more declared source paths and larger graph/context results.
2. Test at least one finalization recovery/rejection round under the same safety margin.
3. Independently adjudicate candidate ground truth before using any output for benchmark scoring.
4. Obtain separate explicit operator authorization before any live C3 dispatch.

Do not increase the 30,720-token hard ceiling or remove protected recovery rounds to make a case fit. Live C3 remains prohibited pending the above work and separate explicit operator confirmation.
