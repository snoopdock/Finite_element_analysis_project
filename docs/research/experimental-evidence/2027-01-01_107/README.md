# S1.107 — Request, expansion and reference batch binding

The [Stage 1 change](https://github.com/snoopdock/Finite_element_analysis_project/commit/7c9442302102f5c9d5d69e993d730e77ed9a9138) adds a test helper to the cumulative gate. It checks the five request fields against the fixture, the ordinal against the enumeration index, direction against the request, and the effective selector against the sorted fixture selector. For the reference route it requires the empty list created by this observer. That representation is specific to these fixtures. Production and historical observers remain unchanged.

## Scope and decision

[1,119 historical visits](occurrences107.csv) at sites 92–95 belong to 162 of the [336 original IDs](ids107.csv). These are the same IDs as S1.106 at different pass positions. The reviewer verifies the source expressions, historical order, normalized diagnostics, fixture parameters, typed values and control schedules, and excludes the prior 18,722 positions. It also checks the registered dispatch count and restoration count.

| Assertion | Historical visits | Current visits |
| --- | ---: | ---: |
| Request fields | 211 | 142 |
| Expansion ordinal and direction | 395 | 266 |
| Effective selector | 395 | 266 |
| Reference native batches | 118 | 80 |

Among 274 successor procedures, 101 have one matching selected sequence, 25 have two historical copies for one current sequence and 148 have no selected visits. The 62 historical E procedures remain separate, including 36 with selected visits. [S1.104–107 now classify 19,841 of 36,642 gaps](summary107.json), leaving 16,801 outside review. All 336 original wrapper failures remain open. The inner procedures cannot establish wrapper recovery or replace the second execution. No credit granted. OI-10, OI-11 and OI-12 remain open, C09 blocked and authority on hold.

## Mutation results

The [probe](probe107.py) evaluates the original predicates in the observed frame with one field replaced at a time. The [candidate replay](candidate107.py) also calls the checked helper on clean inputs before and after each site's trials and requires the changed field as the rejection reason. These are repeated trials on individual predicates. Acceptance here does not imply downstream acceptance or a production defect.

| Replacement | Historical trials | Current trials | Original predicate | Checked helper on current trials |
| --- | ---: | ---: | --- | --- |
| Wrong value, order or container | 2,762 | 1,860 | Rejected | Rejected |
| Boolean for integer 0 or 1 | 380 | 256 | Accepted | Rejected |
| Equal floating-point value for integer | 503 | 338 | Accepted | Rejected |
| Other false value for empty list | 590 | 400 | Accepted | Rejected |

The last row covers None, False, zero, an empty tuple and an empty dictionary. The [candidate summary](candidate_summary.json) counts 2,854 rejections across 754 visits. The replay job enforces the helper results through assertions. The saved trial flags describe the original expressions. The offline verifier checks the complete replay document against its predecessor except for commit and tree, then recounts the scheduled trials. The check covers ordinal and direction at observed positions. It cannot independently establish the completeness of a traversal.

## Evidence and reproduction

The [initial run](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53105904116) stopped at an unterminated module docstring before any observations. Its diagnostics are retained separately. The [first validation](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53106335957) passed the candidate replay but failed 25 cumulative checks. The documentation suffix was text while the reconstruction read bytes. The [correction](https://github.com/snoopdock/Finite_element_analysis_project/commit/1593da0f19d13667fddc489df157869f77f91ced) encodes the suffix as UTF-8. Removing it restored all three predecessor Git blob IDs. Both original validation artifacts are in diagnostics. The [corrected probe](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53105923230) and [validation](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53107826837) supply the observations and replay. See [run index](runs.md) and [manifest](manifest.json) for ZIP identifiers and digests.

Run from this directory on main with the original observation and replay ZIPs extracted from the observations bundle.

```sh
python3 review107.py "$PROBE"
python3 verify_candidate.py "$PROBE" "$REPLAY"
python3 challenge107.py "$PROBE" "$REPLAY"
git diff --exit-code -- ids107.csv occurrences107.csv summary107.json candidate_summary.json
```

To rebuild the baseline first, run `python3 baseline107.py "$ORIGINAL"` with the original S1.87 observation ZIP. The preservation workflow also checks the validation report, JUnit, engine test log and cumulative gate digest.

## Proposed S1.108

Review the 72 gaps at sites 96–105 for repeated edge identity, graph copying, path identity and evidence multiplicity.
