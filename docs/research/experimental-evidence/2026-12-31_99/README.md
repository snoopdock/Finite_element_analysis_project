# S1.99 — Source prerequisite applicability

**All 336 historical IDs have a successor review assignment. No full wrapper has earned credit.** The failing checks protected reproducibility of specific transformations. The obligation to establish which implementation ran and what it did survives those transformations.

[Per-ID obligations](obligations.csv) · [Results](summary99.json) · [Pinned snapshots](snapshots.json) · [Verifier](source99.py) · [S1.98 inventory](../2026-12-31_98/README.md)

## Decisions

| Observed stop on S1.87 | Original purpose | Required successor evidence |
| --- | --- | --- |
| 124 adjacency rewrites at comparative helper line 55 | Unique source cut for B and E, indexed adjacency and a common admission boundary | Preserve occurrence order, direction, duplicates, aliases, stop and rejection behavior on the 62 B fixtures. Map each E shared helper to its corresponding B owner while preserving the original E identity. |
| 128 normalized blob checks at production helper line 45 | Bind the original B cut to production after removing the kernel import and translating its alias | Establish the registered class bodies, loaded kernel, receiver eligibility, dependencies, call order, noninterference and restoration. |
| 84 producer rewrites at comparative helper line 55 | Unique P construction from e54 prior to comparing P and U under the same procedures | Establish actual producer and receiver reach for 78 IDs. Separately require builder isolation for one ID and untagged provider behavior for five. Check both sides before relying on receipt equality. |

The CSV retains fixture and original failure digests. Its review_id is the S1.100 lookup key. Only the 62 E rows point to a different ID. The 274 distinct owners do not reduce the original population.

## Source reconstruction

The [independent job](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52949796691) checked out four pinned revisions. The verifier reads B/E rewrite anchors as syntax data and applies them with exact multiplicity. It reconstructs P from e54 and checks three source hashes against the historical qualification pins before applying U's builder and token substitutions.

- Reconstructed B equals all three normalized e54 production files byte for byte. Among six compared methods, E differs from B in walk only.
- The measured reference file still has one exact import template. Its normalized blob is `3f11771dd8c3854ebf49d20601c8f07fcdeb3c5c`, unlike the required `338045c173af1ec9cf50734ba344e3fbe4d4ca4a`. Both backend files contain the import statement but lack the exact following blank-line template. These are additional static findings. The observed wrapper stopped first at the reference blob.
- All three old candidate return anchors are absent. Reconstructed U and measured code have identical argument declarations for the six methods. Two reference producer bodies match structurally. The walk passes provider rows through receiver admission. Three backend methods replace eight inequalities with type-sensitive comparisons. Two NetworkX comparisons also reverse operand order. The verifier accounts for these changes on disposable syntax trees and rejects unexplained differences.
- The e54 and measured definitions of drive, State, Pending, Examination and Hit match structurally. Helpers and global bindings can still change behavior. All nine audited files in the S1.87 and S1.98 snapshots are byte-identical. This limited comparison cannot establish whole-tree, installed-package or runtime identity.

## Behavioral boundary

The verifier isolates the exact pinned projection_equal definition. Six paired controls ran in both argument directions. Nested Boolean versus zero, a Boolean versus integer mapping key, integer versus float and opposite signed zeros compare equal under ordinary Python equality and unequal under projection_equal. Both comparators accept reordered mappings and reject reordered sequences.

These are differences in the comparison rule. The experiment does not show whether every value can enter the production graph or which backend encounters it. Check reachable payloads, operand direction, failure order and diagnostics under S1.101. Keep the 47 effect-token Boolean cases and six missing-token failures separate from backend projection equality.

## Reproduction and stopping rule

With Python 3.12, create four checkouts under a common directory using the commit IDs, directory names and relative paths in snapshots.json. Run in this report directory.

```sh
python -m unittest -v test_source99
python source99.py /path/to/snapshots ../2026-12-31_98/wrappers.csv rebuilt
cmp rebuilt/summary99.json summary99.json
cmp rebuilt/obligations.csv obligations.csv
```

S1.100 joins each original ID and ordered site from the 351-site inventory to a specific witness or an explicit gap. Preserve differences in multiplicity, exception contexts and helper entry. S1.101 owns adverse controls and actual route evidence. S1.102 owns independent disposition. No automatic C09 reopening, historical credit, production edit or timeout increase follows.

## Validation

[Stage 1 commit](https://github.com/snoopdock/Finite_element_analysis_project/commit/2f87e057bdc87e902b4f2d66a78b64dc08df71e0) · [Run index](runs.md) · [Manifest](manifest.json)

Seven Stage 1 push workflows passed. G3.0.115 attempt 1 reached the 1,800-second limit after 3,510 progress markers. S1.94 also stopped at this count. The active test and cause remain unconfirmed. Attempt 2 used the same source, engine, scope and timeout. JUnit recorded 3,837 targeted passes in 1,326.735 seconds with zero skips, failures or errors. All 60 independent tests passed. Evidence and catalog verification succeeded. The published summary digest matches reconstruction. This result preserves all original wrapper failures.
