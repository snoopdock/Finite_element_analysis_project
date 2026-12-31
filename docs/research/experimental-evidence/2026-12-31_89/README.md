# S1.89 | Exception propagation and historical assertion sensitivity

[Per-ID comparisons](report89.json) · [Supplemental counts](sensitivity.json) · [Replay](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52887352124) · [Previous review](../2026-12-30_88/README.md)

## Decision

The historical forwarding observer added one traceback frame in all eight investigated cases. Removing exactly the recorded forwarded frame at test_f2k6_production_traversal.py line 98 leaves the same file, qualified function and line sequence, exception type name, message, marker relationship and assertion location. Fresh positive probes passed on both sides for all 153 selected identities. The candidate probe uses registered method objects during the measured B calls. It still installs historical A for comparison. These observations establish a bounded result for this cohort and these inputs.

Seven message substitutions and one replacement of a marker with a different exception of the same type and message failed at their intended assertions on each side. All 16 rejections were expected. The probe changes pytest's captured exception after propagation in isolated negative processes. This tests the sensitivity of the actual predicates to contaminated witnesses. It does not inject a production defect or exercise every possible exception route.

Every historical wrapper disposition remains INSUFFICIENT_EVIDENCE. Preserve all original failures. The 54 failed direct probes from S1.88 are outside this cohort. C09 stays BLOCKED with zero credit, OI-12 OPEN and authority HOLD.

## Evidence separation

| Historical replay | IDs | Aligned helper passes | Separate historical passes | Separate candidate passes |
|---|---:|---:|---:|---:|
| e46 comparative B | 62 | 2,704 | 34 | 955 |
| e54 focused production | 91 | 3,875 | 0 | 0 |

Alignment requires ordered equality of path, source blob and line, including repeated passes. The comparison excludes entry-module passes and retains all original events. The two separate lists in each row record event offsets and exact sites under a finite blob and line allowlist for e46. These are source and installation obligations, not equivalent predicates. A missing pass cannot be inferred from a line visit. Unvisited checks remain unproved.

The historical list contains 32 selector inverse checks across eight fixtures and two baseline source checks. The current list contains 930 source and method checks, 24 selector inverse checks and one producer registration check. The independent byte comparison verified the embedded historical traversal against all 11,360 bytes from e46. Reapplying the original absence, multiplicity and blob checks reconstructed the exact predecessor. This checks the frozen fixture separately from runtime reach. In particular the current inverse lacks the explicit old-block absence assertion.

Of 6,579 aligned pass events, 5,611 explanation strings matched, including all 68 longer than the old observer limit. The current hook saves the full text pytest supplies. Pytest itself can abbreviate values. Another 952 displays differed only in hexadecimal strings, four in decimal keys, eight in traceback length and four displayed different checkout paths. These categories describe diagnostics only. The comparison separately checked typed receipt fields. As in S1.88, 141 differed only in variant identity and 12 also in a single indexed source leaf.

## Reproduction and limits

Use Python 3.11 in this directory with the [original experiment ZIP](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52887352124/artifacts/18298027370) as probe89.zip. Supply stage and e46 checkout roots at the exact revisions in [the workflow](../../../../.github/workflows/s189-probe.yml). The stage measurement is 7bc0961fbb92ae975de4c3acca74195460813baa. The later G3 inventory commit is separate.

```sh
python -m unittest -v test_review89
python review89.py probe89.zip > rebuilt.json
cmp rebuilt.json report89.json
python sensitivity.py probe89.zip "$STAGE" "$E46" > supplemental.json
cmp supplemental.json sensitivity.json
```

The supplemental checker rejects 153 missing call records, 153 altered reach records and 153 property substitutions. These are offline checker controls. The 16 live negative tests above are independent. Compare the original event arrays at the zero-based historical and current offsets in the report. Refer to the immutable ZIP for full explanations, receipts, entry events, sources, pytest output and dependencies. For the next investigation preserve the actual producer trust boundary and separate source installation from live behavior.

## Validation

[Run index](runs.md) · [Manifest](manifest.json) · [Stage1 commit](https://github.com/snoopdock/Finite_element_analysis_project/commit/0698279b7a6f0a48ed1e9c6157f95c4238d536f9)

G3.0.115 passed 3,837 targeted tests with zero skips, errors or failures in 1,127.395 seconds, plus 60 independent engine tests. Evidence verification, split publication and catalog verification succeeded. Seven automatic stage1 workflows passed. A separate clean runner reproduced both reports byte for byte. The measured code remains at the pinned S1.87 target. The stage1 commit updates the cumulative gate and milestone records only.
