# G02.4c — Publication after connector restoration

2026-12-14 | Scope: main only. MDP-HOLD-001 remains suspended.

The original preflight report is intentionally preserved byte-for-byte, including its historical statement that the connector was unavailable. This receipt supersedes only that publication status. The previously prepared repository package (ZIP SHA-256 c44fdc7b0bea93de1c7d5b3ade7702af977acd1b9bb0e4a944a685d369d5d602) has been recovered from the original local archive. All nine file Git blob hashes match the package exactly. No implementation or evidence was altered to facilitate publication.

GitHub authentication and repository reads restored. Parent main a7ea7cf580956d37ca7a235debd4b421600c2a5c; stage1/section-uuids observed d8cc4f001b2dfe5dfc65e3382a285f42586a5d33 before publication. No stage1 writes. Frozen reference, contract and G02.4b certificate identities reverified on the parent revision. The offline result's exact satisfaction sets also agree with the committed G02.4b N certificate (reconstructed from that certificate and the frozen atomic sets, resulting JSON blob exactly matches the original offline result). This is an evidence identity comparison, not a second native run.

Status remains OFFLINE_BINARY_CONFIRMED_LIVE_GTS_PENDING. Manual dispatch of groove_historical_ctl_qualification.yml on main required. No hosted Java8 or live-GTS result inferred. Original workflow is unchanged and does not enforce main in YAML; select main explicitly. No source patches, no altered native inputs, no MDP resumption.

| Package file | Exact Git blob |
|---|---|
| HistoricalCtl.java | 4611292559ece269979c371a0dfa88f479a76498 |
| run_g024c.py | 3c49d0028685981572c0d2809a1e7f7044c010b8 |
| verify_g024c.py | ad6666747c092e9293024f65a32d323b7ff7d157 |
| test_g024c_evidence.py | 7ee33a1f9f435501b0a1898d01444667fde6ca83 |
| g024c-offline-native-ctl.log | 3926c6b3a0965246e9bb3a7777fa02f0e166ffcf |
| g024c-offline-result.json | e6c313d58c555369da327ed8342b2b6312102250 |
| g024c-preflight.log | 8d564ab85fc0f58784a1b9e9cae63a80e22f3eaf |
| GROOVE-G02.4c-historical-ctl-binary-preflight.md | db035afe412e8303049b8798fb331fb26f76dae2 |
| groove_historical_ctl_qualification.yml | 530d78159940f82503f3b604bc6acdd92805fdce |
