# S1.108 — Repeated edges, ownership, path order and evidence identity

Two repeated edge positions can refer to the same object, two equal objects, or one shared object in a detached copy. On the P5 fixtures, the direct reference engine retained the input graph. The reference service made a detached copy and preserved the internal alias. NetworkX and SciPy used two distinct edge objects. In each repeated-edge result, two examinations yielded one evidence record. An internally shared object still leaves exact position attribution ambiguous for the reference capture.

The [Stage 1 test helper](https://github.com/snoopdock/Finite_element_analysis_project/commit/a416e5a74cd0bf6ad25213478dfdd65daf1516de) checks fixture-specific typed observations against fixed expectations. The [probe](probe108.py) derives identity flags with Python object identity comparisons, then records edge data, traversal order, counts and evidence IDs as applicable. The two tied paths share a graph fingerprint, endpoints and relation. The order of the chosen evidence IDs distinguishes them. Production and historical observers remain unchanged.

## Historical scope

[72 gap visits](occurrences108.csv) across 42 IDs include 13 historical E IDs. Six earlier M links at site 96 remain separate. The review verifies assertion positions and offsets, normalized diagnostics, fixture parameters, phase outcomes, restoration, registered dispatch counts and non-overlap with 19,841 prior positions. Across all [336 IDs](ids108.csv), 62 are historical E. Of 274 successors, 32 reproduce one sequence, three reproduce one sequence for two historical copies and 239 have no selected visits. The three paired cases are legacy_alias_reverse, trusted_alias and trusted_bypass.

| Sites | Observation | Gap visits |
| --- | --- | ---: |
| 96 | Input edge alias | 18 |
| 97–99 | Result equality and reference or optional ownership | 18 |
| 100–102 | Equal payloads, reversed ties and both endpoints | 27 |
| 103–105 | Detached reference copy with shared positions | 9 |

The [historical summary](summary108.json) records 186 rejections and 108 acceptances among 294 isolated changes on gap visits. S1.104–108 classify 19,913 of 36,642 gaps, leaving 16,729 outside review. All 36,642 retain zero credit. These inner procedures cannot resolve the 336 historical wrapper failures. OI-10, OI-11 and OI-12 remain open, C09 blocked and authority on hold.

## Current replay

Across all 53 current visits, including six prior links, the original expressions rejected 134 of 211 changes. The [checked replay](candidate_summary.json) rejected all 211. Counts measure repeated predicate trials. Individual assertions check limited properties, so an accepted change can still be rejected elsewhere. The comparison establishes sensitivity of a test helper for these fixtures. It does not establish a production defect or a general rule for graph copying.

| Change accepted by the isolated expression | Trials |
| --- | ---: |
| Different edge source with the same alias pattern | 27 |
| Floating-point 2.0 for integer 2 | 20 |
| Extra edge position | 10 |
| Different evidence ID with unchanged count | 8 |
| Empty path or swapped tied paths | 12 |

The [first probe](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53120574667) recorded endpoints without evidence IDs. The [expanded probe](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53120870871) adds evidence IDs, step detail and a same-count substitution. The verifier reduces all three expanded observation documents to their original fields and requires exact agreement. The [initial replay](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53121256263/job/164496805694) failed because the driver omitted the clean signature variable. The [corrected replay](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53121422124) and [full validation job](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53121256263/job/164496806034) use the same Stage 1 commit. The original combined workflow retains the failed replay status. The [driver](candidate108.py) checks clean signatures before and after changes and requires a site-specific exception for each change. Saved flags describe the original predicate. The offline verifier checks the complete candidate observation document except for the expected revision change and recounts the trial schedules.

## Reproduction

Use the [run index](runs.md) and [manifest](manifest.json) to extract the original ZIPs from the release bundles. Run from this directory on main with the expanded probe, corrected replay and preliminary probe paths.

```sh
python3 review108.py "$PROBE"
python3 verify_candidate.py "$PROBE" "$REPLAY" "$PRELIMINARY"
python3 challenge108.py "$PROBE" "$REPLAY"
git diff --exit-code -- ids108.csv occurrences108.csv summary108.json candidate_summary.json
```

To regenerate the diagnostic baseline first, run `python3 baseline108.py "$ORIGINAL"` using the original S1.87 ZIP. The preservation job checks JUnit, engine tests, the recorded summary digest and archive checksums.

## Proposed S1.109

Review parity, failure accounting, unstable selectors and service report binding together at sites 107–122. Keep prior links separate from new gaps.
