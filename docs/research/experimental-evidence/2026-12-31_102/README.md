# S1.102 — Independent disposition

[Stage 1 candidate](https://github.com/snoopdock/Finite_element_analysis_project/commit/ab56f5121854e4111f2295de43c7d0330cc4d093) · [Ledger](disposition.csv) · [Input and output digests](summary102.json)

The independent join of five pinned tables found 62 historical E installations, 50 successor IDs with a failed control and 224 with insufficient evidence. No complete successor was accepted. All 336 original failures retain zero credit. Across 351 sites, 36,642 of 40,109 historical assertion occurrences remain unmatched.

The 50 comprise 47 unguarded Boolean substitutions (including 25 shared P/U cases and six incidental missing-token exceptions) and three enclosing checks accepting the wrong reason. The historical E counterpart adds no successor. These findings concern test evidence. Production behavior is unchanged.

Stop the S1.99–102 review here. Before reassessment, require exact rejection reasons for both wrong_mapping controls and false_exact_cap, explicit token validation before indexing, and an occurrence-level justification or replacement for each gap. Keep the separate 789 structural cases and M4 environment, native, interaction, timing and memory requirements open. OI-10, OI-11 and OI-12 OPEN. C09 BLOCKED. Authority HOLD.

## How to read a decision

The status describes the successor obligation. Each original wrapper remains insufficient. Historical E rows point to a B owner for follow-up only. The E wrong_mapping escape is retained in failed_control without counting it again. FAILED means a targeted adverse check exposed a weakness in the observer or enclosing check. INSUFFICIENT means at least one historical assertion lacks evidence even where a narrow probe passed. Neither category establishes a production defect.

The first_gap column is a one-based occurrence in the S1.100 site_order for the same nodeid. Look up first_site in [coverage](../2026-12-31_100/coverage.csv). M denotes the measured prefix. W marks a narrow witness, P and U identify paired producer observations, E is a historical reference and G is unmatched. The 3,116 prefix passes, 289 direct links, 62 E references and 36,642 unmatched occurrences sum to 40,109. The 25 common-mode cases are a subset of the 47 Boolean observations.

## Reproduction

From this directory run `python3 -m unittest -v test_disposition`, then `python3 disposition.py` and `git diff --exit-code -- disposition.csv summary102.json`. Python 3.11 or newer suffices. The verifier uses five SHA-256 pinned CSVs from main commit 52c020b60aedefba45dd59b64c25cdaf2c877dea and imports no previous decision logic. This independently reconciles recorded observations. It does not repeat the original experiments. Stage 1 separately derives and checks the three ID set digests.

## Validation

[Validation and replay](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52977394093) passed on the pinned candidate after a retry of the validation job. Attempt one passed the independent replay and 60 engine tests but timed out at 1,800 seconds during the targeted suite. Its failed verification prevented catalog publication. Keep artifact 18336262800 in diagnostics.zip. The retry used the unchanged candidate, profile and timeout. All seven Stage 1 push workflows passed. The archive check requires 3,837 targeted passes with zero skips, failures or errors, 60 engine tests, and the S1.102 summary digest in the gate evidence. [Manifest](manifest.json) · [Preserved evidence](https://github.com/snoopdock/Finite_element_analysis_project/releases/tag/research-2026-12-31_102)
