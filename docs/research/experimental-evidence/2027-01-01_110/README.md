# S1.110 — NetworkX adjacency delivery and counters

The [Stage 1 change](https://github.com/snoopdock/Finite_element_analysis_project/commit/dd0e5499622a47278ce70c835f892ff4847c5886) adds a fixture-specific test helper to the cumulative gate. The adapter returns three raw records. The test wrapper logs them before it optionally removes the last one. The [probe](probe110.py) captures the wrapper return separately by reading a copy of the tuple iterator. This leaves the engine's iterator untouched. It observes the available IDs at return time and does not establish how many items the caller consumed.

| NetworkX context fixture | Logged IDs | IDs offered to caller | Adjacency attempts | Success / parity verified | Failure / parity failed | Walk attempts |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Positive | 0, 1, 2 | 0, 1, 2 | 1 | 1 / 1 | 0 / 0 | 0 |
| Missing occurrence | 0, 1, 2 | 0, 1 | 1 | 0 / 0 | 1 / 1 | 0 |

The successful query preserved both positions of the equal-payload edges. The missing occurrence triggered the expected context parity exception. The raw log alone cannot distinguish these cases. The checker binds the raw tokens, payloads and parallel-edge keys to the returned IDs and checks typed counters separately.

The previously linked site 129 covers deliberate bypass and ignored-read controls in NetworkX and SciPy. Both variants visit a, b and c and reproduce the original result. The bypass does not invoke the perturbed adapter function. The ignored-read fixture invokes it and discards the returned data. Output equality therefore cannot identify which path ran. These controls exercise deliberately modified tests. No production behavior or historical observer changed.

## Coverage and limits

The [occurrence ledger](occurrences110.csv) covers 27 gaps in six IDs, including two historical E IDs. Site 126 and site 129 account for 12 W and six E links recorded separately. The [ID ledger](ids110.csv) retains all 336 original IDs. Among the 274 current routes, 12 reproduce a selected sequence, including four with gaps and eight with only prior links. Another 262 have no selected visits. The 62 historical E routes remain separate.

| Scope | Visits | Changes | Isolated predicates rejected | Isolated predicates accepted |
| --- | ---: | ---: | ---: | ---: |
| Historical gaps only | 27 | 204 | 72 | 132 |
| Current gap visits | 18 | 136 | 48 | 88 |
| Current prior links | 12 | 52 | 20 | 32 |

The [candidate comparison](candidate_summary.json) covers all 188 current trials. The stricter helper rejected all 188. The 120 acceptances by the original expressions include 48 changes to logged records or delivery, 48 numeric substitutions in counters and 24 changes to the recorded visits or read path. Mutations run on isolated copies of assertion inputs. Some changes concern fields outside an individual expression's scope. These counts do not imply that the complete engine accepted bad queries.

[S1.104–110 classify 20,222 of 36,642 gaps](summary110.json). Another 16,420 await review. No credit granted. All 336 historical wrapper failures remain open because the replay exercises inner procedures. OI-10, OI-11 and OI-12 remain open, C09 blocked and authority on hold.

## Evidence and reproduction

The [initial attempt](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53149211231) installed a profiler that conflicted with an existing restoration assertion. Its 13 failed current routes are preserved as diagnostics and excluded from the review. The [corrected probe](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53149554151) uses the existing dispatch trace and retains the profiler restoration assertion. [Validation and replay](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53150038756) use the same Stage 1 commit. The [candidate driver](candidate110.py) requires clean checks before and after changes and a site-specific rejection for each change. Trial flags record the original expression's behavior. The offline verifier checks complete replay equality apart from revision identifiers and recounts the trial schedules.

Use the [run index](runs.md) and [manifest](manifest.json) to locate the original ZIPs in the observations bundle. From this directory on main, run the following commands with the archive paths.

```sh
python3 review110.py "$PROBE"
python3 verify_candidate.py "$PROBE" "$REPLAY"
python3 challenge110.py "$PROBE" "$REPLAY"
git diff --exit-code -- ids110.csv occurrences110.csv summary110.json candidate_summary.json
```

To regenerate the baseline first, run `python3 baseline110.py "$ORIGINAL"` with the original S1.87 ZIP. The preservation job checks JUnit, the engine log, the summary digest recorded by the gate and the archived checksums.

## Proposed S1.111

Review sites 130–137 for source identity, mutation placement, method isolation, syntax-tree comparison, compiled filenames and the expected failure diagnostic. These sites contain 61 gaps.
