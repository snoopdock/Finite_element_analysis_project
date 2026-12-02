# AE-46 M74-R01 — Final bounded acceptance

2026-12-02. **CLOSED for the declared repository-scale workload and tested protocol v4 configuration.** Exact accepted source: `e03c0dca3168dfabd9531245b9e2d74119a6b2a2`. This record supersedes the pending closure status in AE-46-M74-R01-V4-Validation-and-Test-Harness-Correction.md; historical reports remain intact. F1b is no longer blocked by M74-R01.

## 1. Independent evidence reconciliation

| Campaign | Run | Outcome |
|---|---|---|
| G3.0.4 manual validation | [46829222254](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46829222254) | 237/237 targeted, 53/53 validation engine, no failures/errors/skips |
| E85/E88 native conformance | [46822239908](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46822239908) | All five backend jobs and summary pass; six-group experiment executed |
| M7.4 task and G4 acceptance | [46822239801](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46822239801) | All five selected full-source cases executed and passed; all seven jobs passed |

Manual job 143281816767, attempt 1, Python 3.11.18, G3.0.4, regression_mode profile, 19 declared modules; 237 targeted passes in 22.87 s including 15 adapter and 18 stream protocol tests. The previously failing early-audit rejection passed as part of the complete suite. Central engine revision `55bdd0aa9950d811282880dd34dd441e46e1589d`. Full regression not requested. Evidence report finished 2026-12-02 07:02:07 UTC. Independently counted all JUnit cases, matched report-listed hashes and sizes for three log/XML files, checked all four JSON sidecars, recomputed CAS bundle hash, checked size and five overlapping inner and outer evidence files; receipt and catalog entry bind source/profile/run and passed outcome.

| Evidence | SHA-256 |
|---|---|
| Manual artifact ZIP 15580080020 (323829 bytes) | fdc9f2921721350ed10970329332f70047233d873d200b1a3638c5bf43ec8329 |
| Report | f2bfd1cb03f2b34bb739f7e98913b4981b8442c7a722a0a6b1f758248914f634 |
| Targeted XML | f52cb41938af6a85b8915c78a967115ddf7f7fb82696968d1ab327cdba715764 |
| CAS bundle (1626872 bytes) | 62e082a78c4387ea3dfa8b6ef8ead5172c2100a045068a17018486926c71ec0b |
| Receipt | 5dc92a1969f7e3f85aea7650aa69c40cca26778dd5168bfc0922d8db4dddf552 |
| Catalog entry | 0d4af599aef7f2d61b827d6326aee28e5929f36f01ebf3e846887da5a494c494 |
| Catalog index | 2d8abdb945c289982d3180fb1243db15557205b688a61682593705411ef15d5e |

All ten downloaded native artifact ZIPs independently hashed against GitHub artifact metadata; all ten E85/E88 JSON reports inspected and exact source revision and passed status checked; all ten M7.4 JUnit reports and five full-source task summaries examined. This is artifact integrity and observed test-outcome reconciliation, not independent replay of computations or cryptographic attestation of an untrusted backend.

| Campaign | Backend | Artifact ID | Verified ZIP SHA-256 |
|---|---|---:|---|
| E85/E88 | NetworkX | 15575847515 | 2ce944638fcad977eebe148ab57589d83ef81a899551fc91dcec12634f5f162a |
| E85/E88 | SciPy | 15576455120 | ebc5fd45f6ff018ecd6200011c0916eaacb181eeca104ff834cb053eaaa4e9c6 |
| E85/E88 | igraph | 15576101684 | 7e177f54de909d800377b3fbd66a1f8c06d45aed589df3b8c638373a89a83004 |
| E85/E88 | graph-tool | 15575154774 | f9aeb50dac6ca100a34c36b7fa26e9299a09d5b4d64801cacc7bf59c6397858a |
| E85/E88 | SNAP | 15576525038 | e13a963fdf4277c517154c7aa036146c66d0fe9103ca673a29df2675e50badd4 |
| M7.4 | NetworkX | 15576633891 | 147281935d603bdb8cb484f6f3bf960222a935b9885656a00cc912adf904c32e |
| M7.4 | SciPy | 15576332407 | 299106927c500bd3351301eab239ee2aef6e6f197cd01250175d6c3fb5cd7233 |
| M7.4 | igraph | 15577136651 | 9cacf23afc0cd11f991c181e5550929c7403052438ed4d1d661ce22991a6cd8d |
| M7.4 | graph-tool | 15576876014 | 5b948019b3b8f7d600c3bd12713593499ffc8573faccd46e0949e3f9abf86be8 |
| M7.4 | SNAP | 15576327773 | 35cada5232c9728e935d3af70456a1c404f74f3c4f540e8f2959b034207d6673 |

## 2. Expanded controlled experiment

E85 SNAP job 143258548714 logs, CPython 3.9.25, 8192 edges, eight sweeps each (65536 access iterations per group), fresh restricted containers with identical graph topology and attributes. Record per-sweep RssAnon bytes after garbage collection. All exact-value assertions passed. The experiment is diagnostic, not a performance competition.

| Group | Start anon bytes | End anon bytes | Delta bytes | Peak RSS start/end bytes |
|---|---:|---:|---:|---|
| Python control | 32309248 | 32309248 | 0 | 50941952 / 50941952 |
| Named integer | 32305152 | 39587840 | 7282688 | 51113984 / 58454016 |
| Named string | 32305152 | 39587840 | 7282688 | 51060736 / 58400768 |
| Indexed integer | 32301056 | 32301056 | 0 | 51027968 / 51027968 |
| Indexed string | 32296960 | 32296960 | 0 | 51007488 / 51007488 |
| Topology | 32305152 | 32305152 | 0 | 51134464 / 51396608 |

Named groups' identical anonymous RSS deltas by sweep (bytes): 0, 815104, 1740800, 2662400, 3588096, 4509696, 5435392, 6356992, 7282688. Other four groups have zero anon delta at every sampled boundary. Named growth is 111.125 bytes per iteration in this experiment; prior independent v3 experiment ~111.0625. Indexed getters isolate the access mechanism while preserving returned attribute values; native topology group also stable in anonymous RSS. Strong causal evidence for repeated named attribute access as the operational accumulation mechanism. Not a proof that a specific SWIG statement in the published source was compiled into the installed wheel; cannot claim zero allocations, absence of leaks at arbitrary scale, or upstream bug repair. The expanded experiment logs, not the native JSON artifact, are the basis for this table.

## 3. Conformance and task qualification

All E85 reports: 7/7 cases, exact projection roundtrip, 34 native adjacency lookups, 14 successful parity-verified queries; all E88 reports: 9 indexed fixture files, 26 nodes, 41 edge occurrences, 45 native adjacency lookups, 43 successful parity-verified queries, no parity failures, side-effect flags false. SNAP protocol tests, live Docker lifecycle, teardown, task suitability and mutation integrity steps succeeded; native reports exact source. No native semantic loss is indicated for these fixtures. Composite isolated SNAP projection is native topology plus integer slots and sealed worker-owned JSON records; not a claim native string columns remain present.

M7.4 resolver job 143258548237, gate 143264532742; selected SNAP job 143258648205; NetworkX 143258648289, SciPy 143258648291, igraph 143258648270, graph-tool 143258648286. Each non-SNAP backend 44 targeted pass, 160 targeted skip, one full-source pass/four other-backend skips; SNAP 46 targeted pass/158 skip, one full-source pass/four other-backend skips. Total 227 passing execution instances, 818 skips, zero failures/errors, 1045 collected instances, not unique test counts. Verified selected test name for every backend in actual JUnit, no selected skip.

All five full-source summaries: 2350 indexed files, 14306 nodes, 52359 edge occurrences, 19 native traversal queries each (95 total), structural source module:analysis.acquisition_adapter -> module:research.evidence; dependency chain further module:research.article_sectioner; impact source file:analysis/acquisition_adapter.py, owner module:analysis.acquisition_adapter, 61 impact candidates, incomplete. Exact test source checks all public task results against independent reference semantics, selected backend/native mode, positive native adjacency and edge read counters, successful attempted queries and parity, immutable caller graph, no source modification, honest incomplete impact semantics. Incompleteness does not establish full impact closure, repository runtime execution or approval; actual truncation/cycle cause not emitted. SNAP strict JUnit gate confirms execution. SNAP full-source elapsed 422.96 s (not an algorithm speed ranking).

## 4. Resource qualification

| Measure | Observed |
|---|---:|
| Canonical record payload bytes | 28318101 |
| Payload SHA-256 | ded65c2a3a9d3014a619ce0344f02d0e159db14e2e241aa3af520d5acb2d9233 |
| Hypothetical v1 single frame bytes | 28384925 |
| Largest record bytes | 902 |
| Initialization batches | 66 |
| Maximum request frame bytes | 652847 |
| Maximum response frame bytes | 652793 |
| Maximum response stream bytes | 29586978 |
| Cumulative response pages | 2868 |
| Seal peak RSS bytes | 118018048 |
| Seal cgroup current bytes | 97107968 |
| Completed full native audits | 39 |
| Audit-3 peak RSS bytes | 128221184 |
| Final peak RSS bytes | 128348160 |
| Maximum sampled audit cgroup current bytes | 105447424 |
| Maximum sampled audit cgroup peak bytes | 106799104 |
| Final cgroup current bytes | 105254912 |
| Audit-3 anonymous RSS KiB | 101204 |
| Maximum post-warmup anonymous RSS KiB | 101208 |
| Measured drift KiB | 4 |
| Allowed drift KiB | 16384 |

Final peak RSS ~122.40 MiB, ~31.88% of 384 MiB guard, ~23.91% of 512 MiB hard envelope. Headroom to guard ~261.60 MiB. Post-warmup max anonymous drift 4 KiB (0.0244% of 16 MiB allowance); not the same statistic as peak process RSS (increases 124 KiB between audit 3 and final). 39 audits satisfy 1+2*19 and minimum 20. This implies 2599935 complete record examinations and 4641936 indexed native attribute reads, excluding additional adjacency and seal probes, based on the verified v4 implementation. Prior v4 campaign 46816353376 also completed 39 audits and passed drift limit (260 KiB), but manual/E85 incomplete due to now-corrected harness. Current campaign all green.

Individual frame bound 16 MiB; aggregate snapshot cap 64 MiB, response cap 96 MiB; memory guard 384 MiB, container ceiling 512 MiB unchanged. These remain admission policy, not universal capacity guarantees. Original single-frame barrier resolved by staged transfer rather than increased frame limit. Native readback/parity frequency unchanged. No selected workload skip or silent backend fallback.

## 5. Closure decision and residual qualifications

- M74-R01: accepted for protocol v4, exact tested source and bounded workload.
- Required corrected early-audit test: PASS. E85/E88 native and lifecycle tests: PASS. Six-group causal mechanism experiment: PASS. M7.4 all selected backends and memory-drift gate: PASS.
- Source-level hypothesis remains in previous report: suspicious SWIG TStr conversion ownership/cleanup. Do not patch upstream wheel based solely on source similarity. If accumulation returns, use exact binary build provenance, Memray/native allocation stacks, Valgrind or sanitizer-enabled rebuild, then decide correction.
- Keep finite-scope monitoring; larger graphs, extended-duration soak, host memory/CPU, concurrency, all possible traversal inputs, full regression, Windows, supported-runtime migration and underlying native binding safety are not qualified here. CPython 3.9 runtime lifecycle remains separate debt. No new resource envelope or relaxation of integrity checks is authorized.
- Carry forward future Graph Engine responsibilities: bounded projection lifetimes and storage, task-specific projections with completeness contracts, empirical resource estimation, immutable snapshot/provenance-aware reuse, incremental computations with justified invalidation, separate operational and conformance policies. No implementation or reduction in current checks at this step. Future Scientific Supervisor consumes graph infrastructure and assesses literary quality and scientific claim/evidence validity independently; graph engine is not an authority on scientific truth.
- F1b may resume as its own finite compatibility-preserving intervention (neutral traversal direction contract extraction per prior roadmap). Do not combine with resource redesign, Supervisor implementation, or backend competition.
- This acceptance record and roadmap update only; no production, test, workflow, profile or main changes, no new branch, no local repository tests executed. Tested source above remains the evidence anchor, not the later documentation-only commit.
