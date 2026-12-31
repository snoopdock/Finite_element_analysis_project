# S1.103 — Corrective qualification

[Stage 1 candidate](https://github.com/snoopdock/Finite_element_analysis_project/commit/decab27391dba76608cffb40091818c676a5a05f) · [Prior decisions](../2026-12-31_102/disposition.csv) · [Probe](controls103.py)

The runner checks the actual successor procedures under the S1.101 harness. It leaves the historical source pins intact. The 47 token controls use the S1.93 positional witnesses. Each must reject False for zero and a missing first token, then reject a wrong integer at every effect visit in separate attempts. The other three must reject a different failure with the same prefix at the second check. Both the clean and restored runs must return the same receipts. The 25 shared P/U cases each count once on the current route.

This protocol is separate from the G3.0.115 inventory. Even a clean result applies only to the checked successor runner. It cannot grant historical credit or establish production behavior.

## Results

[Live controls](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52992005324/job/164076654777) passed all 50 IDs. Each clean run and replay matched its S1.101 parameters and receipt. The runner rejected 226 substitutions.

| Challenge | Rejections | Expected diagnostic |
| --- | ---: | --- |
| False in place of zero | 47 | non-integer |
| Absent token before indexing | 47 | missing |
| Incorrect integer at each effect position | 129 | wrong position |
| Wrong result binding instead of a keyed-reference failure | 2 | C: result binding |
| Extra event instead of a terminal failure | 1 | B: ordered candidate/effect events |

Only the new runner checks these conditions. It uses isolated test hooks, so it must run serially within its Python process. It leaves registered production methods and the historical capture helpers intact after the call. The replay covers the selected input fixtures on CPython 3.11. It does not establish a general absence of observer faults or independently execute both historical P/U installations.

## Remaining work

[314 sites with unmatched occurrences](gaps.csv) are sorted by occurrence count. The three status columns refer to the S1.102 partition. There are 11,077 unmatched occurrences among the 50 challenged IDs, 20,509 among the 224 insufficient IDs and 5,056 among the 62 historical E IDs. The 36,642 total is unchanged. Repeated visits to one assertion count separately.

For S1.104, examine the historical rewrite and compiled-method identity checks at sites 187 and 195 together with the AST comparisons at 283, 284 and 337. These five sites account for 8,800 occurrences. Separate checks needed only to construct historical variants from obligations that still protect the live implementation. Require an explicit replacement or a documented historical scope for each occurrence before changing its disposition.

## Reproduction

Use the original controls archive 18341595214.zip. Run `python review103.py 18341595214.zip`, `python challenge_review.py 18341595214.zip` and `python gaps.py` here. Compare summary103.json and gaps.csv with the committed files. Eight negative checks cover lost IDs, type confusion, wrong exceptions, missed later visits, substituted reasons, shared receipt drift, missing restoration and replay drift.

[Baseline hashes](baseline.json) come from stage.json in S1.101 artifact 18330903241 (SHA-256 e5a4420f297d72fa8a1dfed00bdcab6ea162ac2a9423835f11133aefca8c8465). For each failed S1.102 ID, hash the UTF-8 bytes of `json.dumps([row["params"],row["receipts"]],sort_keys=True)` with SHA-256. The review compares the original baseline with the new clean run before accepting its replay.

## S1.103a validation correction

[Three original attempts](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52992005324) each exceeded 1,800 seconds after passing 60 independent engine tests. The [first two logs](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53001818456) contain 467 and 3,830 passing markers respectively. Neither is a completed JUnit result. No counts are combined across revisions or attempts.

[Stage 1 revision](https://github.com/snoopdock/Finite_element_analysis_project/commit/14874760a1374aa07d311d84d226fde1212a521d) retains one successful reconstruction of the S1.88 through S1.103a predecessor chain. It compares the ordered rows, modes, blob IDs, tree pins and restoration maps and returns detached lists. Manifest reads and earlier checks remain outside this reuse. Full Git tree serialization still bypasses the P10 cache above 3,196 entries. The new single-entry result is separate and test-only. It holds a snapshot of the 3,235 current rows and the reconstructed rows until eviction, explicit clearing or process exit.

[Control job](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53006668634/job/164125966491) checked detached output, rejection of changed path, mode, blob, duplicate, tree pin and restoration map, and replayed all 50 IDs. Five identical calls on this runner took 0.3264 s for full reconstruction versus 0.0791 s for one miss and four hits. This single ordered measurement cannot establish the timeout cause or an end-to-end speedup. Run the independent comparison with `python compare103a.py 18341595214.zip 18346582282.zip`.

## Regression evidence

[Runs and archives](runs.md) · [Manifest](manifest.json) · [Reviewed counts](summary103.json)

S1.103a passed all 16 validation steps under the original 1,800-second bound. The original S1.103 attempts remain failed. Preserve timeout diagnostics alongside successful evidence. The recurring timeout is a validation reliability issue. No cause has been established. The archive workflow checks 3,837 targeted passes with no errors, failures or skips and verifies the candidate and S1.103 population digest.
