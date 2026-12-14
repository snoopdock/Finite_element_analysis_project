# G02.4c — Hosted historical CTL qualification and defect replication

2026-12-14 | Separate GROOVE research on main. MDP-HOLD-001 unchanged. Status PASS_SCOPED_HISTORICAL_CTL. G02.4d pending. Supersedes only pending-live disposition of [binary preflight](GROOVE-G02.4c-historical-ctl-binary-preflight.md) and [publication receipt](GROOVE-G02.4c-publication-receipt.md). No source patch or qualification of known defective operators.

## Evidence identity

[Run 49277251712 / job 151610524767](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49277251712/job/151610524767), attempt 1, all eight listed steps successful. Main dispatched f509e44f7822d555a22b0f2977a4d821b25dbbc0; one commit after 505fa961995e74ab84539bd11956e4af69721914, only nine generated graphify files changed. Exact source blobs: HistoricalCtl.java 4611292559ece269979c371a0dfa88f479a76498, run_g024c.py 3c49d0028685981572c0d2809a1e7f7044c010b8, verify_g024c.py ad6666747c092e9293024f65a32d323b7ff7d157. Frozen G02.4a contract 7f8df272b92968d193741980376c969277aab207, G02.4b certificate a33635615f95fd853f50b7ea0e41409914c9783f, relation 502296b81330c12f25c8f73930865018dbff3468 reverified at dispatch revision. Java Temurin 8.0.514+1 (1.8.0_514), original stable GROOVE 5.7.0. Exact binary and grammar pins accepted, historical missing JUnit manifest entry unchanged, no installation. Compiler success, native_exit=0, verification_exit=0, grammar unchanged. No change to prior qualification sources.

[Artifact 16745935930](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49277251712/artifacts/16745935930) downloaded, 45707 bytes, SHA-256 40bf3aa011bf37134c1c2a9abc23f73b10d7913e97b013c79e28c4eb95169af6 matches API/upload log. Eleven unique entries CRC verified. live-ctl.log 326953 bytes SHA-256 6f1c36cf536ccba3bdcbc2a5fb22d0870dc2367ab5c811c1b88a543161c61f51. Exact local verifier source hash matches dispatched blob; validate_graph, independent_marks and check_output rerun on actual live log, output fields equal hosted verification and receipt. Before/after grammar inventories byte identical. Full frozen-file validation executed on host, not rerun with files in local Python. Separate V8 readback compared all six complete semantic marking sets to exact committed G02.4b N certificate. Full verification and receipt JSON reconstructed from exact offline record (marks and controls checked equal locally), hosted metadata and artifact; Git blob hashes match downloaded originals exactly (3b314c76a1656566542bf037dca36159022985ba and 30f56919bcd395e25c3775e37aa8445c66fef906). Local review JSON blob 2a90b36a413c6856dbd3321e2bc85253f41de882. Raw archive not duplicated in repository; retention 14 days. Local re-execution is of evidence checker, not new native JVM campaign.

## Live closure, role and state correspondence

Native BFS closure record false false false 0 240 1164: no next state, no interruption, no acceptor termination, zero open, 240 state additions and 1164 transition additions. All state status, no residual matches and type checks passed per native runner. 2812 node records, 4304 edges, 720 direct property census records, exact semantic graph carriers, relation and multiplicity. Actual transition role census BINARY 806 (create-msg/forward/discard/leader), FLAG 358 (hasLeader/hasMsg); actual label.text() equals action name in all observed transitions. These are native observed roles, no longer merely inferred from source for this profile. 155 of 240 native numeric IDs map to a different semantic state than G02.3e; state mapping from graph data, not IDs, used in all checks. This further supports G02.3e-L01; not a claim scheduler alone caused differences.

| Formula | Initial | Satisfying states |
|---|---|---:|
| CTL-01 | true | 240 |
| CTL-02 | true | 240 |
| CTL-03 | false | 120 |
| CTL-04 | true | 120 |
| CTL-05 | true | 240 |
| CTL-06 | false | 119 |

All 1440 formula-state and 720 atomic-state markings agree exactly, including with archive replay on Java21. Atom counts H120 M238 U0. CTL-06 exactly 119, not T's 240: confirms full native relation N for tested live CTLMarker Model facade. No general assertion about arbitrary CTL formula or CLI GTSModel equivalence. CTL-07/08 reference only.

## Boolean defects and conformance boundary

All twelve raw constant truth-table controls tested at all states for constant consistency. Six failures versus standard semantics, exact reproduction of source-derived prediction and offline native binary result. Wrong cases: false -> false, true -> false, false <- false, false <- true, false <-> true, true <-> false. Implication and reverse implication behave as OR; equivalence always true in tested truth tables, consistent with compiled bytecode. All twelve explicit safe Boolean alternatives correct; both malformed/unsupported CTL parser controls rejected. Six discrepancies are required diagnostic evidence, not silently normalized or counted as standard conformance. G02.4a-L02 now CONFIRMED_HISTORICAL_BINARY_LIVE_AND_REPLAY, restricted to this exact historical binary/profile. Not a general proof of correctness for safe forms, not modern binary qualification or official MDP OI disposition.

G02.4a-L01 CTL half confirmed for native CTLMarker facade, role census acquired for LTL half; historical LTLStrategy path progression and CLI -ltl remain to be tested. No native LTL/fairness verdict here. No full proof/morphism replay in this CTL-specific run; prior G02.3d/e retains that evidence. Hosted workflow did not rerun all eight offline adversarial tests; those remain separate recorded preflight. Evidence checker tolerates two Java preference informational lines in raw log. No full generic parser qualification or CLI execution. No new engineering or stage1 writes. MDP suspended.

## Next gate G02.4d

Use exact grammar/distribution Java8, explicit historical native LTLStrategy and CycleAcceptor route, fresh per-formula execution, actual binary edge progression and propositions verified, unbounded or demonstrably exhausted product search for positive verdicts, nonempty valid counterexample lassos for negative verdicts. Compare LTL-01–05 against frozen T, reference-only LTL-06 and fairness remain separate. Test CLI -ltl independently, never use exit status alone. Check native product witness completeness (G02.4a-L04) and distinguish engine-emitted from reconstructed lasso. Do not equate GTS closure with Büchi-product exhaustion. No G02.4d code dispatched in this review.
