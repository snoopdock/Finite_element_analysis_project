# S1.98 — Historical equivalence consolidation

**Close the narrow classification inventory. Keep full wrapper equivalence open.** Every measured wrapper stops at a source prerequisite. The S1.88–S1.97 experiments establish selected behavior independently. No wrapper earns transferred credit.

[Wrapper work list](wrappers.csv) · [Assertion sites](sites.csv) · [Totals and hashes](summary98.json) · [S1.97 classification](../2026-12-31_97/README.md) · [Stage 1 review plan](https://github.com/snoopdock/Finite_element_analysis_project/blob/aad2ab30bccf13799522ad47e64757a4e7956b50/docs/audit-engine/AE-46-Structural-Organization-Roadmap.md)

## Where execution stopped

The [original observation archive](../2026-12-30_87/manifest.json) contains frozen e46 and e54 executions and the measured S1.87 replay. The measured sequence of passing assertion sites was a strict prefix of the frozen sequence for every ID. The source guards below identify revision-specific assumptions. Whether a replacement preserves what each guarded test was intended to check requires separate evidence.

| First unmet prerequisite | IDs | Frozen pass events | Measured pass events | ID/site pairs without a measured pass |
| --- | ---: | ---: | ---: | ---: |
| Adjacency source rewrite, comparative wrapper | 124 | 10,384 | 148 | 4,852 |
| Normalized traversal blob, focused wrapper | 128 | 10,355 | 2,800 | 4,277 |
| Producer source rewrite, unified wrapper | 84 | 19,370 | 168 | 4,212 |
| **Total** | **336** | **40,109** | **3,116** | **13,341** |

Of 351 distinct passing sites, 317 appear only on frozen revisions. Another 27 pass for some measured IDs but lack a pass for other IDs that reached them on frozen revisions. Seven appear for all their original IDs. Even these seven need scrutiny for changed multiplicity, inputs or semantics. The 13,341 count is a list of comparisons to reconcile, including ones covered by later probes. It cannot measure distinct defects or remaining engineering effort.

## Interpreting the work list

Look up the full node ID in wrappers.csv. Join the numbers in frozen_site_order and missing_site_ids to the site column in sites.csv. The measured order is the first measured entries in frozen_site_order. Repetitions are retained. The source keys are path, Git blob and line. The CSVs include the original failure and fixture digests and the qualifying predicate or historical-installation disposition. For example, an ID that stops before a helper may have a later independent predicate observation even though its original measured sequence contains no pass for that site.

Only pytest passing assertion events are counted. Entry events, expected-exception contexts, unevaluated branches, individual clauses within a compound assertion and uninstrumented code require separate inspection. The prefix comparison does not compare full witness values. Raw events and call paths remain in the pinned ZIP. The 274 IDs with a named result and 62 historical E installations exhaust the narrow inventory.

## Adverse findings

- All 47 nonempty controls in the [S1.92 token experiment](../2026-12-31_92/README.md) accepted False for zero on the unguarded measured path. Of these, 25 paired cases caught a one-sided difference but accepted the same fault on both sides. The other 22 were single-path cases.
- Six of those 47 also failed explicit missing-token rejection. The unguarded igraph observer indexed a list with None. [S1.93](../2026-12-31_93/README.md) demonstrates a separate guard. [S1.97](../2026-12-31_97/README.md) preserves the unguarded failure. These are test-witness findings. No claim of spontaneous corruption in normal production follows.
- Keep route eligibility separate from method execution. [S1.95](../2026-12-31_95/README.md) recorded 31 IDs without a true receiver binding. [S1.96](../2026-12-31_96/README.md) separated one builder and five untagged provider cases from producer execution.

## Proposed stopping rule

1. **S1.99** maps each of the three source prerequisites to its original purpose and any applicable successor. Retain the original source failures. Require a reason for each historical-only decision.
2. **S1.100** joins all original ID/site occurrences to witnesses and separate probe evidence. Include omitted helpers, exception contexts, entry order, expected multiplicities, fixtures and claimed backend. Mark unmatched evidence insufficient.
3. **S1.101** challenges the applicable observer and route contracts. Include the overlapping 47, six and 25 cohorts above, missing and duplicated observations, trusted binding and recovery. A successor cannot establish historical behavior retroactively.
4. **S1.102** independently reconstructs 336 decisions and tests substitutions or missing evidence. End with a disposition for each applicable obligation and a list of unresolved blockers. Do not auto-extend the programme or approve on aggregate counts.

The [M4 decision](https://github.com/snoopdock/Finite_element_analysis_project/blob/df5fd0b30607718504526fdaa2924bceb8987583/docs/audit-engine/AE-46-S1.86-C09-M4-Integrated-Decision.md) remains controlling. The other 789 structural IDs include 54 with bounded current evidence, one wheel identity, 30 source/inventory anchors and 704 other mappings. Retain separate native, SNAP, timing, memory and same-revision interaction requirements. M4 remains at 8,631 clean, 6 excluded and 1,181 unresolved out of 9,818. OI-10/11/12 remain open, C09 blocked, authority on hold.

## Reproduce

Recover 18251226582.zip from observations.zip in the [S1.87 archive](https://github.com/snoopdock/Finite_element_analysis_project/releases/tag/research-2026-12-30_87). Run Python 3.11 in this directory. The verifier reads ZIP members as data. The pinned ledgers include the S1.87 case file, S1.92 decisions and S1.93–S1.97 reports.

```sh
python -m unittest -v test_consolidate98
python consolidate98.py 18251226582.zip rebuilt
for name in wrappers.csv sites.csv summary98.json; do
  cmp "rebuilt/$name" "$name" || exit 1
done
```

## Validation

[Stage 1 commit](https://github.com/snoopdock/Finite_element_analysis_project/commit/aad2ab30bccf13799522ad47e64757a4e7956b50) · [Run index](runs.md) · [Manifest](manifest.json)

Seven Stage 1 push workflows passed. G3.0.115 passed on the first attempt within the existing 1,800-second limit. JUnit recorded 3,837 targeted passes in 1,376.810 seconds with zero skips, failures or errors. All 60 independent tests passed. Evidence and catalog verification succeeded. The published summary digest matches the independent reconstruction. This validates the assessment and its historical inverse without reclassifying the original wrapper failures.
