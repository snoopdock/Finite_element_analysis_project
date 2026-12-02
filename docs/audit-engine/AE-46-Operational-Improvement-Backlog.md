# AE-46 — Operational improvement backlog and deferred investigation register

Recorded 2026-12-02 at the user's request following M74-R01 acceptance. Status: **DEFERRED / OPEN for future improvement**, not a reopening of M74-R01 and not authorization to change production code now.

## Purpose and activation

Preserve the distinction between observed success, causal inference and unresolved limitations so that future work on the operational Audit Engine can start from evidence rather than rediscovering the same problems. Review these items when planning operational qualification, when resource or integrity telemetry crosses its acceptance envelope, when changing backend/runtime versions, and before expanding to the Scientific Supervisor. Entries below have stable local identifiers for future reports. They are suggested investigation priorities, not a calendar commitment, a formal capacity claim, or a new prerequisite for F1b.

## Evidence anchors

- [M74-R01 final acceptance](AE-46-M74-R01-Final-Acceptance-46829222254.md), tested source `e03c0dca3168dfabd9531245b9e2d74119a6b2a2`; closure commit `f427ccadc500766273e471c7dd1f3d6c93bc270e`.
- [Indexed native attribute access](AE-46-M74-R01-Indexed-Native-Attribute-Access.md).
- [V4 validation and test-harness correction](AE-46-M74-R01-V4-Validation-and-Test-Harness-Correction.md).
- [G3.0.4 manual validation](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46829222254), [E85/E88 including six-group experiment](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46822239908), [M7.4 full-repository acceptance](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46822239801).
- Retain the exact source revision, artifact hashes and experiment design in the final acceptance record; later documentation revisions are not substitutions for the tested source.

## OI-01 — Unresolved SNAP/SWIG allocation ownership mechanism

**Status:** operational workaround qualified; exact upstream defect unproven and unpatched.

Preserved observation and caveat from the acceptance discussion:

> This provides strong experimental evidence that the problematic mechanism is associated with name-based native attribute access, not graph topology, Python orchestration or the size of the returned string.
>
> It also supports the findings from our upstream SWIG source investigation, although the exact defective allocation statement in the installed binary remains unproven.

Interpret this conclusion within the six-group experimental design, not as exclusion of every possible Python, topology or string-related memory issue in other workloads. Eight sweeps of 8,192 records in fresh same-image containers produced identical anonymous RSS increases of 7,282,688 bytes for named integer/string getters (111.125 bytes per access), and zero measured anonymous RSS increase for indexed integer/string getters, topology access and the Python-only control. The v4 composite projection resolves three native column indices once and retains actual native topology/identity verification, sealed semantic payloads and complete audits. It circumvents repeated name conversion rather than repairing the binary.

Candidate source mechanisms (not established binary-level root cause):

- [snap-python SWIG type conversions, pinned upstream revision d53c51b0a26aa7e3e7400b014cdf728948fde80a](https://github.com/snap-stanford/snap-python/blob/d53c51b0a26aa7e3e7400b014cdf728948fde80a/swig/snap_types.i#L174-L208): potential C++ new/free mismatch and unreleased temporary Python encoded bytes reference.
- [SNAP TStr/TRStr ownership and destructor, pinned revision 6924a035aabd1ce0a547b94e995e142f29eb5040](https://github.com/snap-stanford/snap/blob/6924a035aabd1ce0a547b94e995e142f29eb5040/glib-core/dt.h#L346-L435): destructor releases internal reference-counted string storage. Bypassing the destructor is a plausible retention mechanism. Do not equate public source with the installed wheel without provenance.

**Starting point:** recover exact SNAP wheel/container hashes, Python/compiler/ABI/build provenance and matching wrapper sources; repeat the six-group experiment with identical workload and vary call count/name length; use native allocation-stack profiling ([Memray](https://bloomberg.github.io/memray/overview.html)), [Valgrind Memcheck](https://valgrind.org/docs/manual/mc-manual.html), and [LeakSanitizer](https://clang.llvm.org/docs/LeakSanitizer.html) on appropriate diagnostic builds. Distinguish outstanding allocated bytes from allocator retention and RSS. Reproduce the candidate defect in a minimal test, trace ownership on success and exception paths, compare a targeted source repair against an unmodified build, independently qualify the resulting wheel. No blind global replacement of free/delete. If a repair cannot be sustainably maintained, evaluate a direct isolated C++ SNAP worker. Bounded worker rejuvenation may contain demonstrated safe residual allocation growth, not mask memory corruption or waive integrity failures.

**Closure evidence:** traceable binary/source correspondence, reproducible allocation-site evidence, targeted fix or documented deliberate avoidance policy, regression checks for correct release and semantic values, native conformance and full-source resource qualification on the changed binary/runtime. Until then retain the qualification caveat.

## OI-02 — Finite memory qualification and larger workload envelope

**Status:** open beyond accepted scope. Baseline: 2,350 indexed files; 14,306 nodes; 52,359 edge occurrences; 28,318,101 canonical record bytes; 66 batches; 19 native traversal queries and 39 complete audits; peak process RSS 128,348,160 bytes (~122.40 MiB); post-warmup max anonymous drift 4 KiB against 16,384 KiB allowance. An independent earlier v4 run recorded 260 KiB drift. These are finite observations, not proof of indefinite stability.

**Starting point:** systematic graph-size, attribute-volume, degree-distribution, parallel-edge and query-mix scaling; multiple repeated fresh-worker campaigns and long-duration soak, capture current RSS/anonymous RSS, high-water RSS, cgroup current/peak/events, allocations, initialization and audit counts, payload and frame sizes. Include construction, cleanup and repeated snapshot lifecycles; vary concurrency and adverse-but-valid inputs. Preserve failure evidence, quantify variability, guard crossings and transient headroom. Retain the current 16 MiB frame, 64 MiB snapshot, 96 MiB response, 384 MiB guard and 512 MiB container envelope until measurements justify a separate change. No extrapolation to arbitrary graphs or infinite duration.

**Closure evidence:** declared workload classes and measured admission envelope with repeatable acceptance criteria, bounded failure/cleanup behavior, explicit incomplete/refused outcomes, and independent native/reference semantic checks.

## OI-03 — End-to-end host CPU, memory and concurrency

**Status:** open. Isolated SNAP telemetry is not aggregate Python host or GitHub runner resource qualification.

**Starting point:** instrument graph building, canonical snapshot copies, projection construction, serialization, IPC, full readback, parity checks, reference computation and disposal separately. Measure peak and current host/worker memory, aggregate cgroup pressure, CPU seconds and wall time, temporary allocations, artifact bytes and concurrent workload scheduling. Identify duplicated representations and repeated global work. Establish a resource estimator, projection-lifetime policy, admission and cancellation limits, measured safety margins and fail-closed resource refusal. Choose backends by task relevance and demonstrated capability, not a performance competition.

**Closure evidence:** reproducible per-phase measurements, justified host and worker budgets, safe concurrency/cleanup tests and telemetry tied to exact source, graph, backend and configuration.

## OI-04 — Supported runtime and native dependency maintenance

**Status:** open. The qualified isolated SNAP worker used CPython 3.9.25; isolation is not a substitute for security maintenance of an end-of-life runtime.

**Starting point:** examine supported Python versions, wheel availability, pinned native sources and reproducible builds; compare a supported-Python SNAP build with a direct C++ worker retaining the existing bounded protocol. Examine dependency provenance, vulnerability exposure, ABI compatibility and worker isolation. Avoid broad migration without native semantics, teardown, resource and negative-control evidence.

**Closure evidence:** supported and traceable runtime/dependencies (or explicitly justified bounded exception), complete requalification of protocol, native projection and selected workload, secure lifecycle and reproducible build records.

## OI-05 — Coverage and semantic limitations

**Status:** open outside accepted campaigns. Manual 237/237 targeted tests and 53/53 validation-engine tests passed; all five backends passed E85/E88 and selected M7.4 cases. Full repository regression, Windows, other platforms/environments, all possible traversal inputs and external consumers remain unqualified. Impact analysis returned 61 candidates with honest incomplete status; the tests did not establish complete impact closure, actual runtime behavior of the investigated source or approval authority.

**Starting point:** maintain a coverage ledger for input, output, behavior, structure, state/lifecycle, environment and negative cases; run full regression at an appropriate integration gate; investigate actual cause of impact incompleteness (truncation and/or cycle-analysis status) and establish completeness conditions before expanding claims. Test compatibility and resource refusal without converting a failure into an unjustified skip.

**Closure evidence:** explicit scope and executed cases, real native operations where selected, independent reference oracles, preserved provenance and honest bounded results; evidence of completeness only when the applicable conditions are demonstrated.

## OI-06 — Operational computation versus conformance overhead

**Status:** deferred design improvement. Current repeated global pre/post traversal checks and reference parity provide important acceptance guarantees and have not been relaxed.

**Starting point:** examine immutable snapshots, authenticated record commitments, incremental graph updates and evidence-bound result reuse; separate topology and large semantic payloads; task-specific projections with completeness contracts; resource-aware execution. Define validation and operational integrity policies explicitly. Investigate when a valid snapshot/result can safely be reused across queries/commits and the invalidation rules for changes in source revision, graph fingerprint, query, backend, configuration and relevant evidence. A record commitment alone does not establish correct graph-query execution. Keep full readback/reference checks until an alternative has demonstrably equivalent guarantees for its declared scope.

**Closure evidence:** independently reviewed integrity and dependency contracts, negative mutation and stale-cache controls, incremental-versus-full reference equivalence, measured resource benefit and fail-closed fallback to fresh computation when validity cannot be established.

## OI-07 — Transfer to future Scientific Supervisor

**Status:** deferred; not a new feature in this intervention.

Reuse the shared Graph Engine resource, provenance and integrity infrastructure for generated scientific content. Preserve distinct examination of literary quality (clarity, coherence, terminology, organization) and scientific validity (mathematics, logic, physical constraints, evidence, assumptions, uncertainty). Keep scientific claim status and evidence authority with the Supervisor; graph computation does not establish scientific truth by itself. Use references to large scientific objects and dedicated computation rather than indiscriminate replication of payloads. Treat the SNAP investigation as a worked example of hypothesis formation, controlled experimentation, causal intervention, and bounded acceptance.

## OI-08 — Evidence-based adaptive IMPACT change-set admission

**Status:** OPEN / deferred technical debt; explicitly requested 2026-12-02. Preserve current behavior during F2. No replacement threshold has been justified.

**Evidence:** source revision `572ea430da8b30ce6d9fc44e6a6d01fb027b28b7`: [query validation](https://github.com/snoopdock/Finite_element_analysis_project/blob/572ea430da8b30ce6d9fc44e6a6d01fb027b28b7/audit_engine/semantic_audit/graph/queries/validation.py) and [impact analyzer](https://github.com/snoopdock/Finite_element_analysis_project/blob/572ea430da8b30ce6d9fc44e6a6d01fb027b28b7/audit_engine/semantic_audit/graph/analysis/impact.py). The limit 25 is duplicated in validation and MAX_CHANGE_SOURCES. F2a follow-up at source revision `f03456cc009b92290b617b598191f09ddeea80c0` also found the Audit tool boundary: `audit_engine/semantic_audit/ae32b/evidence_tools.py` lines 925–927 advertises 24 additional `changed_nodes` alongside one required `node`; `_graph_impact` lines 2399–2408 independently enforces the 24-selector cap and resolved-source uniqueness. `tests/semantic_graph/test_e86_change_set_impact.py` checks the >25 rejection, duplicate rejection and schema maxItems=24. Treat schema, tool guard, query validation and direct analyzer as a single future policy compatibility surface; changing one is insufficient. Default global node/step budgets 500/3000, maxima 2000/10000, are divided deterministically among sorted sources; cycle caps are 2000 nodes/50000 scanned edges. At 25 sources default allocations are 20 nodes and 120 steps per source, not completeness guarantees. The reviewed source does not establish a scientific justification for 25.

**Investigation:** recover historical rationale; conduct a documented literature review of change-impact analysis, bounded reachability, multi-source traversal, graph complexity and resource admission. Record search protocol, inclusion criteria, applicability and limitations. Model source count, degree, overlap, reachable subgraph, relation filters, depth, evidence volume, cycle work and host/worker budgets. Compare fixed admission against conditional increases AND decreases and alternative allocation strategies, with independently computed known answers, controlled graph families and representative repository snapshots, repeated trials and uncertainty reporting. Include 24/25/26, duplicates, disconnected and highly connected sources, shared reachability, cycles, skewed budgets and adversarial valid graphs. Measure completeness, attribution, deterministic results, resource peaks and refusal/truncation behavior; backend choice remains relevance-based, not a speed contest. Coordinate OI-02/03/05/06.

**Closure:** reviewed literature and reproducible measurements justify a declared admission envelope and conditional policy, with one Audit-owned policy authority, explicit resource refusal versus incomplete versus complete results, no silent evidence loss, compatibility/migration specification and independently qualified native/reference behavior. Do not equate admission with completeness. No automatic increase or decrease until separately authorized and qualified.

## OI-09 — Lossless query intent, identity and replay qualification

**Status:** OPEN; experimentally demonstrated v1 intent loss and replay divergence in G3.0.8 run 46869968735. See [diagnostic evidence and correction](AE-46-S1.20-F2b.2-Validation-Diagnosis-46869968735.md). Overall profile red due to one unrelated incorrect characterization assertion; 28/29 new cases passed. Corrected profile qualification pending. F2b.1 G3.0.7 [acceptance](AE-46-S1.20-F2b.1-Validation-Acceptance-46864144499.md) established v1 shape and finite known answers, not replay fidelity. See [F2b.2 investigation](AE-46-S1.20-F2b.2-Replay-Fidelity-and-Compatibility.md). The v1 result parameters collapse unrestricted versus explicitly empty filters for structural/path, and the unbounded depth sentinel becomes None, which replay interprets as default finite depth. Reused query IDs, distinct source sets and backend metadata also have previously qualified Q01/Q02 identity limitations. Distinguish exact original request, normalized effective intent, semantic computation, execution provenance and lifecycle authority. Native predecessor replay currently defaults to reference; REPLAYED can accompany NO_MATCH or INCOMPLETE. IMPACT, TRAVERSAL and CENTRALITY are not reconstruction-supported; do not enable them merely by extending a mapping.

**GitHub-remediable work:** separate corrective intervention to specify a canonical, versioned, losslessly representable effective-intent record (explicit filter mode, depth mode, source order/cardinality, target, resource constraints, domain/default version), bind it to analysis and graph/context provenance, distinguish semantic identity from execution identity, and retain legacy v1 read/serialization compatibility via explicit adapters or detached metadata. Retain the demonstrated non-injectivity counterexamples of v1 with equal complete artifacts on an empty graph and distinguishing successor graphs as migration controls; never guess missing intent from output or observation absence. Explicitly classify historical records as reconstructible under sufficient evidence, ambiguous/refused, or requiring original request. Preserve current public behavior until change approved and qualified; use independent known-answer graph families, property/metamorphic and negative controls, controlled old/new artifact fixtures, repeated same-snapshot reproduction and changed-snapshot full-recomputation oracle. Investigate IMPACT's effective parameters, policy/version bindings, multi-source allocation, attribution and cycle semantics independently; only enable replay on evidence. Do not alter OI-08 cap or equate depth bounds with completeness.

**Closure:** documented migration, deterministic identity and collision policy, no silent semantic widening/narrowing, explicit refusal for unknown intent, qualified replay/re-evaluation with source/context binding, backend choice recorded and tested; replay results never constitute semantic validation. Run staged CI profiles and retained artifact checks, then cumulative integration/regression/native qualification under OI-05/11.

## OI-10 — Incremental frontier and obligation-selection soundness

**Status:** OPEN; measured executor/reconciliation/selection limitations in [G3.0.8 diagnostic](AE-46-S1.20-F2b.2-Validation-Diagnosis-46869968735.md). Correction to initial hypothesis: profile_analysis uses configured serialized relation parameters only, not observed predicates; _relation_relevant treats an empty profile filter conservatively as unrestricted. The original new assertion expecting a narrowed profile failed; the unchanged normative wildcard test passed. There is no demonstrated wildcard false negative in this case. A conservative empty-filter over-invalidation hypothesis is now tested against fresh recomputation; qualification pending. Executor completion with incorrect reconstructed computation, projection equivalence despite context/backend changes, and loss of independently selected mixed evidence were demonstrated. Evidence-only selection uses exact IDs. These are separate from audit truth or automatic finding resolution. Broader frontier soundness remains open.

**GitHub-remediable work:** first verify and localize failures using pinned CI evidence. Represent open/closed relation scope and bounded/unknown frontier explicitly, account for edge multiplicity, unseen predicates, deletions/additions, paths, context and truncated walks; compare incremental plan/successor decisions with independent full recomputation across finite graph families and property-generated changes. Test false negatives as well as over-invalidation. If the frontier or original intent is unproved, require conservative re-evaluation/refusal. Define scope-sensitive reconciliation (result projection vs context, execution, evidence occurrence and full artifact equality); preserve historical lifecycle. Specify selection semantics for parallel occurrences, mixed/evidence-only selectors, explicit empty versus omitted scope, and ambiguity/cardinality changes; preserve intended independent evidence or explicitly reject unsupported combinations. Keep caller-selected scope and verification authority separate. Review ADR-049 and related contracts, and qualify executor/prerequisite/no-publication paths end to end.

**Closure:** no unexplained false-negative invalidation on declared oracle corpus; explicit treatment of conservative false-positive reassessment; explicit unknown/refusal handling outside scope; preserved normative tests and new behavioral/structural/mutation controls; immutable old artifacts and independent verification; staged GitHub validation with before/after source and evidence hashes. Coordinate OI-06/09.

## OI-11 — Cumulative regression, platform, distribution and backend qualification

**Status:** OPEN / deferred across F2a/F2b.1; G3.0.7 91 targeted + 53 independent engine tests on Linux/Python 3.11.18 does not cover the full suite, Windows, installed distributions or all native behaviors. Earlier F1 and M74 campaigns apply to their pinned revisions/envelopes only.

**GitHub-remediable work:** retain a per-commit coverage ledger; at appropriate integration gates run existing dispatcher with full regression and preserve failures/skips. Build a controlled OS/Python dependency matrix using GitHub-hosted Linux and Windows runners (other platforms where justified), explicitly record unavailable native libraries rather than silently substitute or skip, and isolate SNAP/graph-tool environments; build wheel and sdist and install each in a clean location with no repository import leakage, exercise import identities, package manifests, data exclusion and representative calculations. Reuse F1 packaging tests; F2b.3 handles the immediate packaging baseline and F2b.6 cumulative qualification, remaining broader scope stays here. Execute E85/E88/M7.4 and targeted native/reference correctness controls for each relevant moved boundary; pin source, dependency versions, platform, profile, artifact hashes and capability scope. Do not run a backend competition.

**Closure:** reproducible CI matrix, explicit executed/not-applicable/unavailable/failing cells, successful tests for the declared support envelope, independent artifact verification and documented residual unsupported environments. A hosted Windows runner cannot certify every user Windows configuration.

## OI-12 — Consumer compatibility, static discovery and evidence-retention gaps

**Status:** OPEN / deferred from F2a and F2b.1. Static acquisition is complete within its declared census scope, not runtime call-graph closure; opaque bytecode/binary semantics, dynamic/indirect aliases and external strict readers remain outside evidence. YAML additions preserve prior paths and wire/interpretation identifiers but external readers may reject unknown keys. GitHub artifacts have finite retention.

**GitHub-remediable work:** use pinned repository-wide AST/import/re-export and targeted instrumented runtime traces, explicit selector/workflow/manifest coverage, controlled dynamic and reflective import fixtures, and independently reviewed consumer manifests; classify opaque tracked bytecode and binary fixtures using source correspondence, reproducible generation, fixture format tests and separate hygiene decisions. Do not execute unknown binaries to infer safety. Test legacy reader fixtures against both old/new YAML and v1 artifacts, strict schema/unknown-field behavior, cross-version imports and bidirectional pickle only where explicitly supported and safe, versioned migration/refusal. Archive bounded evidence manifests/digests and essential test outputs under a reviewed retention policy, not wholesale generated artifacts. Review known consumers in GitHub; obtain external consumer versions/fixtures and authority where available, do not claim universal external compatibility.

**Closure:** verified scoped consumer ledger with explicit unresolved rows, controlled compatibility corpus, retained evidence reproducibility, and truthful residual unknowns. GitHub alone cannot enumerate or verify arbitrary third-party/private consumers or all runtime behaviors.

## Review order and policy

When operational improvements are authorized, first review OI-01 if allocation symptoms recur or the binding changes; use OI-02/OI-03 as baseline qualification of capacity and lifecycle; prioritize OI-04 based on runtime/security maintenance; reconcile OI-05 before making broader correctness or completeness claims. OI-06 and OI-07 are later architecture/consumer work with their own specifications. Review OI-08 before changing IMPACT source-count or allocation policy. OI-09 and OI-10 require evidence-led replay/incremental correctness work before broadening replay authority; schedule OI-11 at integration and distribution gates, and OI-12 alongside compatibility changes. At each subsequent AE-46 step, record new actionable limitations with evidence anchor, GitHub-remediable starting point, closure criteria and residual external dependencies; update existing entries rather than duplicate them. Ordering is provisional and may change with measured operational risk.

Do not reopen the accepted M74-R01 scope just because deferred items exist. Do not quietly reinterpret finite acceptance as universal correctness, increase ceilings to hide accumulating allocations, choose an unsupported backend silently, or drop integrity checks. Each new investigation should identify its hypothesis, evidence, exact source/configuration, acceptance scope, result and remaining limitations.

This record is documentation only. No production code, tests, validation profiles, workflows, resource policies or main branch changes; no local tests needed. F1b remains unblocked.
