# S1.109 — Parity accounting, one-shot selectors and service report binding

The [Stage 1 change](https://github.com/snoopdock/Finite_element_analysis_project/commit/fa59e3afa25282555d69ac069aa0c5b783101b91) adds a test helper for the recorded P5 native fault and P6 service fixtures. Production behavior and historical observers remain unchanged.

## What the observations establish

Duplicate native occurrences produced a local fault and an empty event list. Missing occurrences produced a local return followed by an outer parity failure. The one-shot selector reached the walk as an unstable iterator and the first expansion used relation R. The local walk returned, but the outer query failed. No parity verification was credited in these fault cases. The one-shot failure remains a recorded limitation.

The reference service made zero native parity calls. NetworkX and SciPy made one per walk. Impact analysis made two walks with different selectors. The other three service fixtures made one each. The helper checks the analyzer's traversal identity, ordered selector observations, request and call counts, evidence IDs, report and walk fingerprints, memory equality, and the path result where applicable. Selector members are sorted within a request. Request order is retained. Memory equality does not prove that the same object was retained.

## Coverage and decision

The [historical ledger](occurrences109.csv) records 282 gaps at sites 107–122 across 54 IDs, including 18 historical E IDs. Site 114 accounts for six prior links and site 117 for 36. The review preserves those 28 W and 14 E links separately and checks for overlap with all 19,913 previously classified positions. Across [336 IDs](ids109.csv), 36 current routes matched their historical sequence, 238 had no selected visits and 62 historical E IDs had no current route in this review.

| Scope | Visits | Changes | Original predicates rejected | Original predicates accepted |
| --- | ---: | ---: | ---: | ---: |
| Historical gaps only | 282 | 855 | 453 | 402 |
| Current visits including prior links | 216 | 690 | 382 | 308 |

The [candidate replay](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53143308623/job/164565749422) rejected all 690 changes. The 308 accepted by the original expressions include 144 numeric substitutions, eight false values in place of an empty list, 60 selector changes, 24 unrelated evidence IDs and 72 changes to the calls or fingerprints. In particular, checking that every call fingerprint agrees with the report is true for an empty call list. The separate count check protects the original sequence. The new fixture check binds both the number of calls and the expected fingerprint. These counts describe isolated predicate trials. They do not establish that an invalid report could pass the full service or that production is defective.

[S1.104–109 classify 20,195 of 36,642 gaps](summary109.json). Another 16,447 await review. These inner procedures do not resolve the 336 original wrapper failures. All 36,642 gaps retain zero credit. OI-10, OI-11 and OI-12 remain open, C09 blocked and authority on hold.

## Reproduction

The [probe](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53142786992) binds historical locations to the original expressions and evaluates changes in captured frames. The [candidate driver](candidate109.py) checks the original observations before and after changes and requires a site-specific rejection for each mutation. Saved trial flags describe the historical expressions. The [offline comparison](candidate_summary.json) checks the full observation document apart from the revision change and recounts the schedules. The [full validation job](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53143308623/job/164565749100) uses the same candidate.

Use the [run index](runs.md) and [manifest](manifest.json) to locate the original ZIPs in the observations bundle. From this directory on main, run the following commands with the original archive paths.

```sh
python3 review109.py "$PROBE"
python3 verify_candidate.py "$PROBE" "$REPLAY"
python3 challenge109.py "$PROBE" "$REPLAY"
git diff --exit-code -- ids109.csv occurrences109.csv summary109.json candidate_summary.json
```

To reconstruct the pinned baseline first, run `python3 baseline109.py "$ORIGINAL"` with the original S1.87 observation ZIP. The preservation workflow checks the validation report, JUnit results, engine test log, cumulative gate digest and archive checksums.

## Proposed S1.110

Review NetworkX adjacency context, occurrence order and failure counters at sites 123–129. These sites contain 27 gaps. Keep the already linked visits separate.
