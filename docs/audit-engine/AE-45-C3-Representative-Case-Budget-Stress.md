# AE-45 — Representative pinned-case C3 budget stress

**Branch:** `stage1/section-uuids`  
**Code/test commit:** `416150cc5931bbbef1b8b314d650dd6350423547`  
**Validation:** [AE-32D machine verification run 46159095132](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46159095132) — success  
**Companion source/graph workflow:** [run 46159095110](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46159095110) — success  
**Status:** Five representative cases completed the deterministic fake-provider C3 path under the candidate profile. The profile is budget-feasible for these fixtures but has insufficient safety headroom for promotion to live use.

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

## 5. Interpretation: fits, but is not robust

The candidate profile completed all five admitted fake-provider runs without exceeding the hard token ceiling. However, the worst-case remaining headroom was only **87 tokens**, approximately 0.28% of the total budget. Even the largest headroom in the five cases was only 521 tokens.

This is a narrow deterministic fit, not a robust operating margin. Small changes in retrieved evidence, prompt serialization, provider-specific accounting or a recovery attempt could consume the remaining capacity. The `finalization_context_fit` flag means that the selected context variant fit the per-call and protected-reserve checks; it does not mean that the investigation has comfortable cumulative headroom.

Therefore:

- Do not promote the 768/1,024 profile to live C3.
- Do not increase the 30,720-token hard ceiling or remove protected recovery rounds.
- Do not interpret fake-provider completion as model quality or semantic correctness.
- Preserve the current candidate as a measured baseline for prompt-budget optimization.

## 6. Next engineering step

Reduce the finalization prompt without weakening evidence obligations. The current finalization builder includes several potentially duplicative structures: repository-summary evidence is represented in both the evidence ledger and a separate initial-summary view; required-source coverage appears in the finalization evidence payload and the finalization notice; and graph coverage is included alongside a graph contract.

The next change should measure each component's serialized contribution, remove only demonstrably redundant duplication, and preserve:

1. every evidence ID and its response digest;
2. every required source path and complete-read status;
3. the manifest-bound source-reference candidate for each required path;
4. graph-follow-through status and the graph target/relation contract;
5. required context/discovery completion and finalization feedback;
6. the three-round recovery reserve and all hard ceilings.

Add structural tests that compare the compacted payload against the authoritative ledger and assert that no required evidence/path/candidate is lost. Then rerun this same pinned-case matrix and require a declared minimum token headroom before considering any live-dispatch authorization.

Live C3 remains prohibited pending that work and separate explicit operator confirmation.
