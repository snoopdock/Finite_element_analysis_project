# AE-45 — C3 production-budget admission and bounded runtime profile

**Branch:** `stage1/section-uuids`  
**Validation commit:** `860d6348807813b7896e25e0f35566b0b2ab1ace`  
**Status:** Maximum-ceiling profile rejected by the deterministic token guard; a tighter runtime profile completed the deterministic end-to-end fixture. Live C3 remains unauthorized and untested.

## 1. Scope and evidence

This record concerns only the C3 token-reservation envelope. It does not authorize a live provider call and does not establish diagnostic accuracy.

The production-ceiling admission probe and the tighter-profile integration test are in:

- `tests/semantic_audit/test_ae32d_c3_end_to_end.py`
- GitHub Actions [run 46154940070](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46154940070), completed successfully on `stage1/section-uuids` at the validation commit.
- The companion source/graph snapshot workflow is [run 46154940075](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46154940075); its result must be checked separately before this documentation commit is treated as fully workflow-validated.

Both paths use an in-process deterministic fake provider. No live Cloudflare provider was constructed, no credentials were read, and no network request was sent.

## 2. Maximum-ceiling profile: deterministic rejection

The tested maximum profile is:

| Limit | Value |
|---|---:|
| Model rounds | 11 |
| Tool calls | 12 |
| Normal completion tokens per call | 2,048 |
| Finalization completion tokens per call | 6,144 |
| Total reserved-token ceiling | 30,720 |
| Elapsed time | 900 seconds |
| Estimated cost ceiling | USD 0.50 |

The investigator protects three finalization rounds. Each round reserves 1,024 prompt tokens plus the configured finalization completion allowance:

[
R_f = 3(1{,}024 + 6{,}144) = 21{,}504
]

The amount left for evidence-gathering prompts and response reservations is therefore:

[
30{,}720 - 21{,}504 = 9{,}216
]

With a 2,048-token normal completion reservation, the first evidence prompt can consume no more than 7,168 estimated tokens. Subsequent evidence turns share the remaining 9,216-token envelope; they do not receive a fresh allowance.

On the isolated three-file integration fixture, the maximum profile did not complete the required three-turn sequence. One fake-provider response was accepted; the next request attempt was rejected with `estimated_token_budget_exhausted`. The test asserts that the projected reservation exceeds 30,720 and that the protected finalization reserve is exactly 21,504. The budget guard therefore behaves fail-closed. This is an integration-budget failure, not evidence of a defective guard.

The probe deliberately retains the full three-round recovery reserve. It does not raise the total-token ceiling, remove a finalization round, or silently reduce the authorization values.

## 3. Tighter runtime profile: deterministic completion

A second profile was tested without changing any hard ceiling:

| Limit | Runtime value |
|---|---:|
| Model rounds | 5 |
| Tool calls | 12 |
| Normal completion tokens per call | 768 |
| Finalization completion tokens per call | 1,024 |
| Total reserved-token ceiling | 30,720 |
| Elapsed time | 900 seconds |
| Estimated cost ceiling | USD 0.50 |

With five rounds and three reserved finalization rounds, finalization starts at round 3. This leaves two evidence-gathering turns, followed by the first finalization turn and two protected recovery turns.

The protected reserve becomes:

[
R_f = 3(1{,}024 + 1{,}024) = 6{,}144
]

The deterministic integration test completed with three fake-provider responses and asserted:

- the C1 request and C2 graph snapshot remain bound to the same committed source;
- the retained C3 snapshot is verified;
- the graph-follow-through read is complete;
- required source coverage is complete;
- the finalization context fits;
- the total reserved-token estimate remains at or below 30,720;
- one finalization round is used, while the other two remain available for recovery.

This is a **bounded runtime-profile candidate**, not a production authorization and not a live-provider result. The 768/1,024 caps are stricter than the registered 2,048/6,144 maxima. The test demonstrates deterministic budget feasibility for this small fixture only; it does not establish that the model will consistently produce useful tool actions or diagnoses within those output caps.

## 4. Interpretation

The maximum profile's three-round reserve consumes 70% of the total token ceiling before evidence-gathering requests are admitted. The remaining 30% is insufficient for the composed investigation sequence on the current minimal fixture.

The tighter profile improves the allocation in two ways:

1. It reserves fewer output tokens for each finalization/recovery response.
2. It limits the investigation to the two evidence turns demonstrated by the current orchestration contract, while retaining three finalization attempts.

The current implementation already accepts narrower per-call limits through the C0 authorization envelope and carries those exact values through C1, C3 contract validation, and `InvestigationLimits`. No executor-side override or widening is introduced.

## 5. Remaining validation before live C3

The candidate must not be promoted to live use solely because the small fake-provider fixture passes. The next deterministic validation should exercise representative pinned cases with their actual declared scopes, graph retrieval, required source/context reads, and tool catalog. It should record, per case:

- serialized initial prompt characters and estimated tokens;
- cumulative evidence-turn prompt and completion reservations;
- protected finalization reserve and actual finalization-context fit;
- number of evidence turns required for graph follow-through and complete context;
- estimated cost reservation;
- stop reason and remaining token headroom.

The runtime profile should be selected against the distribution of those measured cases, not only the three-file fixture. If representative cases require more than two evidence turns, the round allocation must be revised while preserving the total-token ceiling and explicit recovery reserve.

No live provider dispatch is permitted by this record. It requires separate explicit operator authorization.
