# G02.1 — Hosted runtime qualification result and JUnit dependency disposition

2026-12-14 | Separate GROOVE research under MDP-HOLD-001. Main research only; no production integration or MDP resumption. Predecessor [G02.1 specification](GROOVE-G02.1-runtime-qualification.md).

## Run identity and observed evidence

[Run 49187619020](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49187619020), attempt 1, workflow_dispatch, main, head 861abbd1f8417330b028bbca0e9cf44bfdb56a86. Completed success; both jobs and all reported steps successful. Retrieved run metadata, job steps, complete job logs and artifact metadata via GitHub. Parsed receipt fields below from JSON printed in logs. Artifact archive contents were not independently downloaded/rehashed in this review; artifact SHA values are GitHub-reported metadata cross-checked against upload logs. Do not equate reported artifact digest with independent byte verification.

| Field | Historical | Modern |
|---|---|---|
| Job | 151314958832 | 151314958350 |
| Source policy | auto | auto |
| Accepted URL | https://downloads.sourceforge.net/project/groove/groove/5.7.0/groove-5_7_0-bin.zip | https://github.com/nl-utwente-groove/code/releases/download/release-8_0_0/groove-8_0_0-bin.zip |
| curl exit | 0 | 0 |
| Bytes | 32988998 | 40844507 |
| SHA-256 | c8f879793d0936543963bb849ffc82109cfc6c796c115a42f79db4c50a50bd93 | faf6e67488dacb7b553c7b2ea49a4d3f02d5cba3617d78de90bd66a9c940b152 |
| Archive identity | true | true |
| ZIP entries | 57 | 72 |
| Java setup toolcache | 8.0.514-1 | 21.0.13-2 |
| Java specification | 1.8 | 21 |
| Generator exit/help tokens | 0 / true | 0 / true |
| ModelChecker exit/help tokens | 0 / true | 0 / true |
| Missing CLI manifest paths | ../lib/junit-4_8_2.jar (both) | none (both) |
| Receipt | PASS_SCOPED_CLI_WITH_KNOWN_DEPENDENCY_GAP | PASS_SCOPED_CLI |
| Artifact ID | 16706458645 | 16706886179 |
| Artifact bytes | 9609 | 12925 |
| Artifact SHA-256 (reported) | ab80494335818f6fc46d8cfaa91ec939629da67dd73e59292083ad1cfa138e33 | 4b3cbf753ae96869c4d6a5124b3844c42cbfb0b186796e513db7ddb751d90500 |

Both Linux X64 ubuntu24 image 20261129.29.1. Both archive fingerprints match the pinned owner-provided originals. No repository fallback required, no SourceForge authentication used by workflow. Do not infer permanent future mirror availability. Keep fallback unpopulated. No need to redistribute the old binary at present.

## JUnit 4.8.2 — scope and security

Owner asked whether missing manifest dependency reflects vulnerability. Maven listing https://mvnrepository.com/artifact/junit/junit/4.8.2 identifies release date 2010-10-05, CVE-2020-15250 and newer JUnit 4.13.2. Advisory https://github.com/advisories/GHSA-269g-pwp5-87pp and https://osv.dev/vulnerability/CVE-2020-15250 identify affected versions >=4.7,<4.13.1, local temporary-folder information disclosure when sensitive test files and untrusted local users coexist. Fixed in 4.13.1. Public advisory October 2020 postdates historical distribution May 2017. This does not support a claim that the 2017 distribution excluded JUnit in response to the later published advisory.

Fresh upstream historical source-tree inspection at ef6db92181efb45a4a482c78668d147cf62fc002: lib/junit-4_8_2.jar is present, blob 5b4bb849af9583fec1ea0a0ccc0d571ef49aa8ba, size 237344; .classpath blob 411be6c84cdf077a209c7a9e90ece55959b750d4 references it and test source folder. The checked-in standalone manifest/build.jardesc refer to still older JUnit 3.8.1 and other legacy names; these are not exact distributed CLI manifests. No release packaging script or maintainer statement establishing the reason for omission was recovered. Plausible test dependency exclusion or stale manifest; actual motive unknown. Do not assert no reachable production JUnit call solely from successful help smoke. No independent full transitive dependency analysis or CVE scan performed.

Disposition: leave original distributions unchanged; do not install JUnit 4.8.2 merely to satisfy manifest. If actual grammar execution reaches missing JUnit classes, capture the failing path and assess whether needed; separately authorize any modified dependency profile and verify provenance/API compatibility, with 4.13.2 as possible patched JUnit 4 candidate. Never relabel modified configuration as original native historical distribution. Use isolated ephemeral read-only-permission workflow, no credentials or sensitive inputs to historical engine. Historical binaries remain research-only; broader legacy dependency/security risk not assessed here.

## Gate

Hosted execution and log-receipt examination complete. G02.1 PASS_SCOPED_RUNTIME_AND_CLI with documented historical dependency gap. Does not qualify grammar import, rewrite semantics, model checking, full dependency closure, exact 5.7.0+ historical development build or native equivalence to G01 reference. Artifact archive byte inspection remains unperformed; preserve metadata and logs-derived conclusions. Next G02.2 historical grammar admission: use pinned grammar SHA, original stable 5.7.0 and Java 8, confirm effective rule set, start graph, dangling/alias policy, type and integer semantics, query observation roles; small bounded genuine native steps and structural checks before exhaustive exploration. No further workflow implemented or dispatched in this review. MDP remains suspended at B16/SG-P08.
