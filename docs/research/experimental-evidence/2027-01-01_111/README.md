# S1.111 — Mutation placement, source identity and diagnostic correspondence

## Roadmap position

The [AE-46 roadmap](https://github.com/snoopdock/Finite_element_analysis_project/blob/b76928edd56e094352b2897584c9f76e81e07606/docs/audit-engine/AE-46-Structural-Organization-Roadmap.md) remains in S1, ownership and dependency mapping. The [milestone lineage](https://github.com/snoopdock/Finite_element_analysis_project/blob/b76928edd56e094352b2897584c9f76e81e07606/docs/audit-engine/AE-46-Milestone-Lineage.md) records P8 public consumer qualification and P9 structural organization as closed within scope. P10.8 completed the bounded migration investigation. The Graph Computation Efficiency assessment closed without authorizing production adoption. The overall P7 exit is still unproven. The [open issues](https://github.com/snoopdock/Finite_element_analysis_project/blob/b76928edd56e094352b2897584c9f76e81e07606/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md) include OI-10 soundness, OI-11 regression and backend qualification, and OI-12 compatibility and evidence retention.

C09-M4 accepted a blocked decision. The NetworkX timeout and original historical failures remain relevant to integrated acceptance. OI-12 is addressing the assertion evidence for 336 failed composite test IDs. S2 covers canonical paths and duplication. S3 proposes a bounded consolidation trial, S4 selective module decomposition, S5 Graph Engine boundary consolidation and S6 legacy retirement. This qualification authorizes no migration or production changes.

## What the 61 visits establish

The [first probe](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53154862091) observed the historical sites directly. The [second probe](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53155242541) recorded the actual source snapshot entering the first replacement and the separately located diagnostic check. Removing those added fields and events reproduces the complete first probe documents. The [ledger](occurrences111.csv) retains each original test ID, pass position, source event offset and classification.

| Classification | Visits | Interpretation |
| --- | ---: | --- |
| Direct | 36 | Four current exclusion routes each execute nine matching mutation checks at sites 131–136. |
| Snapshot input | 2 | Two B routes use the original bytes via a stored fixture. Their old site 130 disk assertion does not run. No successor pass position is assigned. |
| Relocated diagnostic | 3 | The current mutation conformance test at line 336 checks the exception prefix. Its exception type, first message line and originating function and line match the historical site 137 cases. |
| Historical E | 20 | Two original E routes have no current execution. |

The [candidate](https://github.com/snoopdock/Finite_element_analysis_project/commit/b76928edd56e094352b2897584c9f76e81e07606) checks the pinned observations in a test-only helper. The [independent reconstruction](recipe111.py) reads the source and replacement literals without executing those fixtures. It verifies the Git blob, four unique progressive edits at lines 236, 261, 270 and 293, and the method inventory. Only the walk method changes. Removing that method leaves matching syntax trees. The [driver](candidate111.py) compares the observed compiled method to a fresh compilation of the fixture module and checks the expected filename and method syntax. These checks are specific to the recorded CPython 3.11 fixtures. They do not establish semantic equivalence of different programs.

| Mutation | Expected assertion in check_math | Origin line |
| --- | --- | ---: |
| FIFO to LIFO | A: distance | 200 |
| Mark on pop | A: vertex domain | 197 |
| Reverse direction | A: closure | 202 |

Across 61 historical visits the isolated expressions rejected 97 of 200 changes. Across 39 current visits the original expressions rejected 63 of 132. The checked helper rejected all 132, including changed bodies with the expected filename and unrelated exceptions with the expected prefix. The snapshot check is separate from those trial counts. Trial flags record the isolated expression. The candidate job checks clean inputs before and after changes and requires a site-specific rejection. These partial checks do not establish failures of the complete engine.

## Remaining work

[The review](summary111.json) adds nine IDs with gaps and preserves the [336-ID ledger](ids111.csv). S1.104–111 have classified 20,283 of 36,642 unmatched historical assertions, up from 20,222. That is 55.35% of this review. All 36,642 retain zero acceptance credit. No original wrapper failure has been cleared. C09 remains blocked and authority remains on hold.

[Remaining positions by site](remaining111.csv) are computed by subtracting the exact test ID and assertion position in each ledger from the pinned inventory. The 16,359 remaining positions span 237 sites across 11 test modules. Reference qualification has 5,631, production traversal 3,250 and comparative feasibility 2,526. These three modules account for 69.73% of the remainder. Counts indicate concentration and do not predict time to closure.

Proposed S1.112 covers native retrieval failure accounting, fault propagation and clean recovery at sites 138–147, with 78 gaps. Preserve the already linked visits separately.

## Reproduction

Use the [index](runs.md) and [manifest](manifest.json) to locate the direct probe, mapped probe and candidate replay ZIPs in the observations bundle. Run from this directory in a checkout of main.

```sh
python3 review111.py "$MAPPED"
python3 verify_candidate.py "$MAPPED" "$REPLAY" "$DIRECT"
python3 challenge111.py "$MAPPED" "$REPLAY"
python3 remaining111.py
git diff --exit-code -- ids111.csv occurrences111.csv summary111.json candidate_summary.json remaining111.csv
```

The optional command `python3 baseline111.py "$ORIGINAL"` rebuilds the pinned baseline from the original S1.87 ZIP. Run `python3.11 recipe111.py "$STAGE_CHECKOUT"` against the pinned Stage 1 candidate for the independent source check. [Validation and replay](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53155643785) use that candidate. Preservation checks JUnit, the engine log, cumulative gate digest and all archive checksums.
