# S1.97 — Empty traversal and igraph rejection

**The narrow classification inventory is complete. Full historical equivalence remains open.** Each of the last 20 IDs has evidence for the ordered candidate/effect assertion. The six nonempty igraph IDs also have an explicit rejection failure.

| Cohort | IDs | Clean path executions | First challenge | Second challenge |
| --- | ---: | ---: | --- | --- |
| Isolated root or empty selector | 14 | 36 | 36 omitted batches rejected | 36 invented effects rejected |
| Nonempty igraph | 6 | 18 | 18 changed positions rejected | 18 incidental indexing errors |

[Per-ID findings](report97.json) · [Probe](run97.py) · [Independent verifier](review97.py) · [Counterexamples](test_review97.py)

## What happened

On the 14 empty traversals, the registered candidate method returned an empty sequence once for root a. The event witness contained one candidate batch. No edges were examined, steps or hits emitted, or stop reason reported. Both deleting that batch and appending an effect failed the original ordered-event assertion at check_prefix line 345. A missing-token check cannot be exercised where no effect occurs.

The six nonempty igraph cases examined 17 edges per path. Increasing the first observed effect position by one failed the same ordered-event assertion. A different test replaced the first pending token (integer zero) with None. All three paths per case stopped at the original effect's list index on line 264 with TypeError. The pending record was restored. This is **CURRENT_BEHAVIOR_FAILS** for explicit missing-token rejection in the unguarded witness. The [S1.93 guard](../2026-12-31_93/README.md) rejects missing tokens explicitly at line 262. Its success does not change the historical result. The injected fault does not show that ordinary production traversal emits missing tokens.

## Method and limits

Six focused B cases ran on frozen e54 and the registered S1.87 replay. Fourteen comparative cases ran on e54 P, e54 U and the registered replay. U challenges let P complete first. The table excludes these preparatory P invocations. Each clean or challenge configuration ran in a separate CPython 3.11 process. Event changes affect only the observation passed to the assertion. The missing-token experiment affects the pending record before observation. Full pytest failure sections are matched by case name because long diffs can truncate messages in the JSON summaries.

The verifier checks exact IDs, source blobs, fixture hashes, revision trees, dependency fingerprint, receiver returns, clean payloads against S1.90, prior S1.92 gaps and S1.93 guarded outcomes. The seven disjoint ID groups are reconstructed from pinned reports. The review covers these fixtures on the measured revision. The Stage 1 gate checks the ID partition and predecessor reconstruction. It does not rerun the research experiment.

## Closure assessment

Of the 336 IDs, 274 have at least one qualified named predicate and 62 have a historical E installation disposition. The six explicit failures overlap the 274. No ID is unclassified at this level. All 336 original wrapper failures retain zero credit. The remaining 789 structural cases stay separate.

Before any broader closure, reconcile source prerequisites and the full set of assertions per wrapper, including checks omitted from narrow comparisons. Keep the six rejection failures and known type sensitivity limits visible. Check current revision, environment, backend reach and interactions independently. OI-10, OI-11 and OI-12 remain open. C09 stays blocked and authority remains on hold.

## Reproduction

Recover 18318329798.zip from observations.zip. Run from this directory with Python 3.11 and assertions enabled.

```sh
python -m unittest -v test_review97
python review97.py 18318329798.zip > rebuilt.json
cmp rebuilt.json report97.json
```

## Validation

[Stage 1 commit](https://github.com/snoopdock/Finite_element_analysis_project/commit/df5fd0b30607718504526fdaa2924bceb8987583) · [Run index](runs.md) · [Manifest](manifest.json)

Seven Stage 1 push workflows passed. G3.0.115 passed on the first attempt within the existing 1,800-second limit. JUnit recorded 3,837 targeted passes in 1,349.775 seconds with zero skips, failures or errors. All 60 independent tests passed. Evidence and catalog verification succeeded. The empty traversal and explicit failure ID digests and report hash match the independent reconstruction. The passing gate preserves the six adverse findings.
