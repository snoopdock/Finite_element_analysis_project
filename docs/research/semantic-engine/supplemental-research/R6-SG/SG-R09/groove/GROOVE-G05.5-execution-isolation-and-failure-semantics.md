# G05.5 — Execution isolation, attempt identity and failure semantics

2026-12-15 | Supplemental research on main | Stage1 read-only | MDP-HOLD-001 unchanged.

## 1. Scope and actual execution boundary
Baseline a6ceeeff6297746c7247b2fa8e60a2ecd0ef6b6c; stage1 commencement 1d901d468da03c3b1a74b9729bc2dc4df8cb3ca6. Two deliberately separate experiments: (a) actual local Linux Node.js v22.16.0 synthetic child-process termination and output rejection, (b) V8 execution of a trusted in-memory attempt ledger around actual pinned G05.2–G05.4 reference functions. The full CTL pipeline was NOT executed inside the synthetic subprocess. No native GROOVE/JVM, production scheduler, production execution authorization, or change to existing budgets. 17 pinned input files independently byte-hashed in V8, including the process probe source and manually transcribed local process receipt; source full SHA256 matched the local execution receipt.

## 2. Actual process probe
Seven sequential child executions on Linux: clean, timeout, cancellation triggered by READY on stderr, output threshold exceeded, nonzero exit with plausible JSON, truncated JSON with exit 0, clean again. All seven matched expected outcome; three children killed by SIGKILL and observed through close; nonzero exit/truncated output discarded; both clean results equal; child's global variable did not appear in parent. No shell, empty child environment, direct child process only. Test limits 2000 ms and 4096 output bytes are local synthetic probe choices, not a production policy. Overflow observed at 8192 bytes because threshold is tested after chunk arrival; it is not a hard pipe/memory cap. Timeout measured by Node timer, not a hard real-time deadline. No CPU/memory enforcement, process tree cleanup, hostile worker containment, Windows portability, simultaneous timeout/cancel arbitration, or robust split-token READY protocol demonstrated. No claim that this probe is a security sandbox. Ordinary JSON.parse is used for synthetic output, not scientific certificate admission.

## 3. Attempt-ledger contract
An admitted prepared CTL input is detached recursively. A trusted harness starts a unique fixture attempt with exact reference route and fixed wire budget; unsupported route is terminal NOT_RUN. The supervisor receives a declared transport status and optional output wire; status is trusted synthetic event, not authenticated OS evidence. Only COMPLETE within wire budget reaches strict G05.2 parsing and the G05.4 mathematical checker. Compare attempt, request, snapshot, closure request, closure attempt, closure certificate and relation profile. Stale identity is separate from invalid certificate, insufficient partial evidence, mathematical disagreement and checker error. The implementation uses named G05.4 error diagnostics to classify disagreement/invalid; a typed result protocol is still needed for production. Terminal outcomes cannot be replaced by late or duplicate completion; no automatic retry, budget escalation or fallback. Stored digest of bounded received output is not retained raw bytes or independent provenance. Oversized wire rejected before parsing; input has already been received as a JS string, so no streaming allocation cap. All unsuccessful outcomes retain UNKNOWN truth; no policy/finding/publication effect.

## 4. Executed lifecycle cases
23 terminal attempt records, three independently verified scoped CTL results, 20 unverified outcomes, seven rejected transition/control requests. Recomputed G05.3 closure digest and G05.4 request/snapshot identity match pinned prior receipt. CTL computations use the actual pinned producer and checker. Distinct attempts produce different envelope digests and identical mathematical payload after removing attempt ID; clean computation after failures also matches. No process freshness or authenticated identity implied.
| Attempt | Execution | Certificate | Truth |
|---|---|---|---|
| fixture-first | COMPLETE | VALID_WITHIN_SCOPE | FALSE |
| fixture-second | COMPLETE | VALID_WITHIN_SCOPE | FALSE |
| fixture-stale-attempt | COMPLETE | STALE | UNKNOWN |
| fixture-stale-request-digest | COMPLETE | STALE | UNKNOWN |
| fixture-stale-snapshot-digest | COMPLETE | STALE | UNKNOWN |
| fixture-stale-closure-digest | COMPLETE | STALE | UNKNOWN |
| fixture-stale-closure-attempt | COMPLETE | STALE | UNKNOWN |
| fixture-stale-profile | COMPLETE | STALE | UNKNOWN |
| fixture-invalid-set | COMPLETE | INVALID | UNKNOWN |
| fixture-disagreement | COMPLETE | DISAGREEMENT | UNKNOWN |
| fixture-native | COMPLETE | INVALID | UNKNOWN |
| fixture-malformed | COMPLETE | INVALID | UNKNOWN |
| fixture-empty | COMPLETE | INVALID | UNKNOWN |
| fixture-timeout | TIMEOUT | NOT_CHECKED | UNKNOWN |
| fixture-cancelled | CANCELLED | NOT_CHECKED | UNKNOWN |
| fixture-resource-limit | RESOURCE_LIMIT | NOT_CHECKED | UNKNOWN |
| fixture-error | ERROR | NOT_CHECKED | UNKNOWN |
| fixture-invalid-output | INVALID_OUTPUT | INVALID | UNKNOWN |
| fixture-partial | PARTIAL | INSUFFICIENT | UNKNOWN |
| fixture-unsupported | UNSUPPORTED | UNSUPPORTED | UNKNOWN |
| fixture-wire-limit | RESOURCE_LIMIT | NOT_CHECKED | UNKNOWN |
| fixture-native-route | NOT_RUN | UNSUPPORTED | UNKNOWN |
| fixture-after-failures | COMPLETE | VALID_WITHIN_SCOPE | FALSE |
Rejected transition controls:
- attempt reuse: unique attempt
- budget escalation: immutable budget
- late success after timeout: terminal attempt
- late success after cancellation: terminal attempt
- duplicate completion: terminal attempt
- unknown attempt: unknown attempt
- partial closure cannot enter exact CTL: insufficient closure

Separate actual bounded closure computation at boundary 15: 1081 discovered states, 1079 expanded, 3813 occurrences, 2 frontier states. Independently verified partial reference, no twoLeaders UNKNOWN, rejected as exact CTL input. A partial relation can retain positive verified evidence; an interrupted transport carrying even a correct complete-looking CTL payload is not automatically accepted.

## 5. Research-local findings
G05.5-L01: process termination and mathematical evidence verification are orthogonal. Exit zero and valid JSON are not mathematical success; timeout, cancellation, output threshold and nonzero exit suppress output admission.
G05.5-L02: stale attempt and dependency bindings must be checked before interpreting mathematical output. Terminal history cannot be rewritten by later completions. A fresh label in a trusted harness is not authenticated execution freshness or global replay protection.
G05.5-L03: output thresholds are not hard allocation limits; a worker can exceed threshold in a delivered chunk, and an in-memory wire already exists before admission. Production needs streaming bounds, process-tree isolation, deadlines, memory/CPU constraints and typed failure contracts. No resource policy changes here.
G05.5-L04: correct mathematical payload submitted under timeout/cancellation/partial status remains unverified for this exact CTL contract. Independently verified partial closure is preserved separately, not silently totalized. Disagreement and invalid evidence remain distinct from computational interruption.
G05.5-L05: the attempt ledger is scoped to one trusted in-memory session, not a durable multi-process scheduler; no crash recovery, authenticated events, cross-session replay prevention, atomic concurrent transitions or checker timeout enforcement. The local process probe and mathematical ledger have not yet been integrated end-to-end.

## 6. Disposition and reproducibility
A09 PASS_SCOPED_SYNTHETIC_LIFECYCLE_AND_LOCAL_CHILD_PROBE; A10 PASS_SCOPED_FIXTURE_ATTEMPTS_NO_PRODUCTION_EFFECT. Full runtime isolation and freshness remain integration blockers. A11/A12 pending G05.6. [Process probe](g055-process-probe.js), [local process receipt](g055-process-probe-receipt.json), [attempt ledger](g055-attempt-ledger.js), [runner](g055-attempt-ledger-runner.js), [ledger receipt](g055-attempt-ledger-receipt.json). Actual local process probe executed using Node; exact serialized ledger module executed in V8, standalone ledger runner not separately executed under Node. Local receipt transcribed from observed output, source hash independently matched. No official OI ledger change, stage1 writes, native execution or MDP resumption. Proposed limits and classification policy are research decisions only.

Disposition PASS_SCOPED_FAILURE_AND_ATTEMPT_ISOLATION_WITH_RUNTIME_BLOCKERS. Next G05.6 integration qualification and separately authorized adoption review. No automatic production promotion.
