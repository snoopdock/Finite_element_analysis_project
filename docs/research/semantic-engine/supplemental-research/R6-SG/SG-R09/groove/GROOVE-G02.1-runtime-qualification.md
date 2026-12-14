# G02.1 — native runtime qualification campaign

2026-12-14 | Separate GROOVE research track under MDP-HOLD-001. Main only, no stage1 changes, no MDP resumption or production integration. [G01](GROOVE-G01-historical-intake-and-modern-source-map.md) remains the predecessor.

## Dispatch

Run [GROOVE - G02.1 Native Runtime Qualification](../../../../../../../.github/workflows/groove_native_runtime_qualification.yml) on main, historical_source=auto. Two independent ubuntu-24.04 matrix jobs (fail-fast disabled), Temurin Java 8 / 21; 15-minute job cap, no automatic push trigger. The major JDK is pinned, not exact patch; logs record actual runtime. Official actions pinned to inspected v6 commits. Checkout uses the dispatch commit and no persisted credentials; contents read only. No secrets or authentication supplied to SourceForge.

## Archive admission

| Version | Exact bytes | SHA-256 |
|---|---:|---|
| 5.7.0 | 32988998 | c8f879793d0936543963bb849ffc82109cfc6c796c115a42f79db4c50a50bd93 |
| 8.0.0 | 40844507 | faf6e67488dacb7b553c7b2ea49a4d3f02d5cba3617d78de90bd66a9c940b152 |

Fresh local calculations from owner uploads; both ZIP CRC checks passed (57 and 72 entries); modern fingerprint matches upstream release metadata. Historical stable distribution is not the exact 5.7.0+ development build. Historical auto tries direct SourceForge mirror dispatch then public download endpoint; bounded HTTPS curl transfers and exact size/hash required before unzip or execution. If neither works, auto accepts only the byte-identical historical ZIP at vendor/groove-5_7_0-bin.zip next to qualify.py. sourceforge forces remote only; repository forces local fallback only. Modern always uses pinned GitHub release URL, no vendoring. No substitute releases or authentication bypass. Error responses, hash mismatches and timeouts are recorded, not accepted. The owner conditionally authorizes uploading the old distribution if remote acquisition fails; no binary uploaded now. If necessary use a normal Git client/Codespaces (file exceeds GitHub's 25 MiB browser repository upload limit but below 100 MiB Git limit), subject to preserving redistribution notices and license; verify license/dependency redistribution before vendoring. The binary connector does not upload arbitrary ZIP files. Keep originals separately.

## Evidence contract

qualify.py requires archive identity, safe path and size checks, ZIP CRC, expected CLI main classes, JAR inventories/hashes and Java major. Checks both native CLI -h exit status and expected usage markers. 5.7.0 manifest references missing ../lib/junit-4_8_2.jar for both entrypoints; this exact known gap is allowed only for a scoped CLI smoke (no dependency replacement). Unexpected missing classpaths fail. 8.0.0 has no missing referenced CLI paths in inspected upload. Record receipt.json, ZIP and JAR inventories, manifests, transfer/runtime/help logs; upload diagnostics even on failed qualification (runner cancellation/setup errors can limit artifacts). Artifact retention 14 days. No third-party binaries in evidence. PASS_SCOPED_CLI or PASS_SCOPED_CLI_WITH_KNOWN_DEPENDENCY_GAP qualify only this bounded runtime and CLI surface, not all dependencies or grammar behavior. FAILED_ACQUISITION, FAILED_ZIP_INTEGRITY, FAILED_JAR_INVENTORY, FAILED_JAVA_RUNTIME, FAILED_CLI_SMOKE are not mathematical verdicts. If setup/checkout fails before receipt creation, inspect job-context and Actions logs, never infer pass.

## Local preflight and limitations

Local exact qualifier SHA-256 9a2f0fede8ceb2a73b028642df7ef4a44b65c204003220d941b3e9daae9de4b4. Python compilation passed. Local 8.0.0 uploaded archive on OpenJDK 21.0.12.1 passed scoped CLI qualification. Historical archive admitted and inventories written but rejected at JAVA_RUNTIME because local Java is 21, not required 8 (expected negative test). Earlier separately executed both historical CLI -h under Java 21 successfully; not Java 8 qualification. Corrupt local fixture rejected at acquisition before extraction. No GitHub runner execution yet, no SourceForge availability claim. No native grammar/model-checking, exact dependency closure or candidate qualification. First successful hosted result is required before G02.2, and actual artifact evidence must be reviewed. No expansion of frozen historical research ledger.
