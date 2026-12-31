# S1.94 — Alternative E applicability and paired B controls

The [Stage 1 roadmap](https://github.com/snoopdock/Finite_element_analysis_project/blob/58c95e66b2aa76c06bb3f6a05118602065e776ac/docs/audit-engine/AE-46-Structural-Organization-Roadmap.md) records the selection of B after G3.0.46. E's compiled installer and absence of the B driver belong to that historical comparison. A shared helper check remains relevant on B for **every one of the 62 pairs**. No current E implementation was synthesized.

| Family | Pairs | Selected witness |
| --- | ---: | --- |
| Admission | 8 | Attempt count |
| Service consumers | 12 | Expected request and capture count |
| Context | 2 | Adjacency attempts |
| C and D exclusions | 3 | Examined count or tree order |
| Legacy pickle | 1 | Restored result |
| P5 | 19 | Captured result identity or query counter |
| P7 | 8 | Operation reference result or initial capture binding |
| P8 | 9 | Retrieval, effect, final parity or fault reach |

## Evidence and limits

[Per-pair assertions](report94.json) · [Selection](plan.py) · [Probe](probe.py) · [Reconstruction](review94.py)

We ran the unmodified e46 comparative wrappers for E and B and replayed B on the pinned S1.87 measured revision through [the registered-method observer](../2026-12-30_88/unwrapped.py). Clean and challenge runs used separate CPython 3.11 processes. Each of 186 clean executions passed. Each of 186 challenges changed a local witness immediately before the first execution of one selected assertion and failed there. The experiment tests detection by the helper, not defect generation in production. A P7 binding check before the offline corruption, for example, gives no new proof of every subsequent disposition.

The verifier checks full IDs, fixture hashes, entry and helper blobs, ordered helper sequences (2,704 passes per lane), rejection prefixes and typed changes at 15 assertion sites. The first measured import of test_f2k6_production_traversal.py checks FOCUSED cardinality at line 203. Its file, blob, position and expression are checked separately. S1.89's existing separation of setup checks remains in force. All 58 entering pairs have the same State count on all three paths. E bypasses the B driver. Two invalid admission and two context cases have zero State entries by design. All six source-frame differences (two C exclusions, three effect faults and one final fingerprint fault) were checked at their recorded paths before comparing the rest of the receipts.

The 62 new B predicate results are disjoint from the [58 prior narrow results](../2026-12-31_92/decisions.json). This leaves 154 IDs without a named predicate disposition after accounting separately for 62 E installations. Each pair contributes only one B result. All 336 wrapper failures remain open with zero credit. No production edits, new backend claims or changes to the other 789 structural cases. OI-10/11/12 open, C09 blocked, authority on hold.

## Reproduce

Recover 18307934435.zip from observations.zip and use Python 3.11 in this directory.

```sh
python -m unittest -v test_review94
python review94.py 18307934435.zip ../s187/cases.json ../2026-12-31_92/decisions.json > rebuilt.json
cmp rebuilt.json report94.json
```

The first probe had a missing logger function. Its archive is retained as a harness failure and excluded from every result above. Next examine the other 83 registered-method cases.

## Validation

[Stage 1 commit](https://github.com/snoopdock/Finite_element_analysis_project/commit/58c95e66b2aa76c06bb3f6a05118602065e776ac) · [Run index](runs.md) · [Manifest](manifest.json)

Seven Stage 1 push workflows passed. The first G3.0.115 attempt timed out after reporting 90% progress. The same commit and engine passed on attempt 2 with the original 1,800-second limit. JUnit recorded 3,837 targeted passes in 1,264.050 seconds with zero skips, failures or errors. All 60 independent tests passed. Evidence and catalog verification succeeded. Both ID digests and the report hash match the independent reconstruction.

S1.93 and S1.94 both reached the timeout on the first attempt. The cause remains unresolved. Retain the incomplete evidence and compare per-test timings and runner conditions before changing validation. Keep the existing scope and deadline.
