# S1.95 — Remaining registered-method predicates

One selected assertion was qualified on each of 83 focused production IDs. The frozen e54 wrapper and the registered-method replay on the measured S1.87 tree each passed all 83 clean cases. All 166 altered witnesses failed at the intended assertion. The scope is 20 distinct assertion sites, with 3,786 ordered helper passes on each clean revision.

| Focused family | IDs | Witness changed before the assertion |
| --- | ---: | --- |
| Prior controls | 62 | Result binding, counters, fault reach or order using the S1.94 selection on distinct focused IDs |
| Reference selector | 12 | Extra effect appended to the observed trace |
| Legacy depth | 4 | Examined count incremented |
| Admission precedence | 2 | Observed exception class replaced |
| Serialized replay | 2 | Extra field in the returned dictionary, with analysis preserved |
| Plain provider | 1 | Comparison baseline removed |

[Report by ID](report95.json) · [Plan](plan95.py) · [Probe](probe.py) · [Verifier](review95.py)

## Evidence boundaries

The CPython 3.11 trace changes only the first local witness at the chosen site. Each revision runs clean and negative invocations in separate processes. These interventions exercise the helper predicates. They do not inject defects into production. The 62 prior controls were independently executed with their own IDs and fixture hashes. No result was inherited from the E/B comparison.

The verifier matches exact ID sets and parameter hashes, entry and helper blobs, assertion order, original and altered values, the prefix before rejection, clean procedure receipts, state and driver counts, and registered method call counts. Eight cases intentionally have no State entry. Both revisions record 191 State entries in total. Of 850 measured method calls, the receiver binding policy returned true for 369. There were 31 IDs without a true result. Calling the registered functions does not establish trusted receiver eligibility for every call.

The verifier checks both variant IDs and all six recorded frame paths before comparing the remaining receipt fields. On the first measured import under legacy_plain, it separately checks the correction module's line 29 assertion on producer and trusted set sizes. The depth_nan witness must contain a raw floating-point NaN. The fixture digest uses the ledger's nonfinite_float representation. A literal object carrying that tag is rejected.

## Reproduction

Recover 18311867654.zip from observations.zip. Run in this directory with Python 3.11 and assertions enabled.

```sh
python -m unittest -v test_review95
python review95.py 18311867654.zip ../s187/cases.json ../2026-12-31_92/decisions.json > rebuilt.json
cmp rebuilt.json report95.json
```

## Disposition

The registered-method group now has a named predicate on each of 153 IDs (8 exception, 62 B and 83 focused). Across 336 IDs this yields 203 with a qualified predicate, 62 historical E installations and 71 without a named disposition. The remaining group consists of 51 producer cases, 14 empty cases and six historical igraph cases. The successor guard in S1.93 leaves the historical igraph limitation intact. Next examine producer-side evidence and separate builder-only cases.

All 336 original wrapper failures retain zero credit. The other 789 structural cases remain separate. OI-10, OI-11 and OI-12 remain open. C09 stays blocked and authority remains on hold.

## Validation

[Stage 1 commit](https://github.com/snoopdock/Finite_element_analysis_project/commit/c2e4f187d943c267bc80842180891222ed10414b) · [Run index](runs.md) · [Manifest](manifest.json)

Seven Stage 1 push workflows passed. G3.0.115 passed on the first attempt within the existing 1,800-second limit. JUnit recorded 3,837 targeted passes in 1,318.763 seconds with zero skips, failures or errors. All 60 independent tests passed. Evidence and catalog verification succeeded. The focused ID digest and report hash match the independent reconstruction. One successful run does not resolve the runtime variation seen in S1.93 and S1.94.
