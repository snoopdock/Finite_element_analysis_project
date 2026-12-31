# S1.93 — Explicit occurrence rejection

The successor observer rejected all 238 injected faults. All six igraph cases reported a missing token before the effect could index by it. Clean receipts and parameters matched the original evidence on both pinned revisions. This result applies to the instrumented observer only.

| Revision | Clean IDs | Missing rejected | False for zero rejected |
| --- | ---: | ---: | ---: |
| S1.87 measured | 62 | 47 | 47 |
| Frozen e54, single | 22 | 22 | 22 |
| Frozen e54, P | 25 | 25 | 25 |
| Frozen e54, U | Same 25 IDs | 25 | 25 |

## Method and limits

[Challenge](challenge.py) installs a test-only trace at effect entry. [The guard](guard.py) rejects absence, requires an exact integer and compares its position to [saved occurrences](positions.json) before the original effect resumes. The oracle comes from S1.90 baseline State.begin returns. It checks reproducibility against a prior observation and cannot exclude a shared error in the original traversal. The 131 measured clean effects include the intentional alias reversal. Fourteen empty cases have no token to challenge. The reversal has its own negative control and is excluded from these first-zero challenges.

Each fault changes the actual pending record at the first effect. For each of the 25 paired IDs, one invocation challenges P, then another allows P to finish and challenges U. This separates rejection on each side even when P would stop the wrapper early. S1.92 separately demonstrated that symmetric Boolean substitutions can evade historical equality. Each injection restores the original object in a finally block. A clean invocation after the challenges reproduces the earlier receipts. The live corruptions cover None and False at zero. Other wrong types and positions are unit controls.

## Reproduction

Run Python 3.11 with assertions enabled in this directory. Supply the original unmodified ZIPs in the order below, recovering them from the corresponding prereleases after Actions expiry.

```sh
python -m unittest -v test_review93
python review93.py 18299588917.zip 18303903617.zip 18306022193.zip > rebuilt.json
cmp rebuilt.json report93.json
```

[Independent reconstruction](review93.py) verifies ZIP and guard hashes, revision trees, dependency fingerprint, exact case sets, typed event order and receipts, rejection sites, lane coverage and restoration counts. It removes only the S1.90 pending_probe instrumentation receipt from the measured baseline. See [per-ID results](report93.json), [S1.90](../2026-12-31_90/README.md) and [S1.92](../2026-12-31_92/README.md).

S1.92 remains at 58 verified narrow predicates and 278 insufficient. All 336 full historical wrappers stay open with zero credit. The remaining 789 structural cases are unchanged. OI-10, OI-11 and OI-12 remain open. C09 stays blocked and authority remains on hold. Next assess the applicability of the 62 Alternative E cases against their paired B controls.

## Validation

[Stage 1 commit](https://github.com/snoopdock/Finite_element_analysis_project/commit/e08d028952a76dd69afc01d9f901599d5315628d) · [Run index](runs.md) · [Manifest](manifest.json)

Seven Stage 1 push workflows passed. G3.0.115 attempt 1 timed out at 99% without a final JUnit report. Preserve it as incomplete. Attempt 2 on the same commit and engine with the same 1,800-second limit passed 3,837 targeted tests in 1,134.537 seconds with zero failures, errors or skips, plus 60 independent engine tests. Evidence and provenance catalog verification passed. The s93_review challenged ID digest and report hash match reconstruction. The observed runtime variation remains a validation risk.
