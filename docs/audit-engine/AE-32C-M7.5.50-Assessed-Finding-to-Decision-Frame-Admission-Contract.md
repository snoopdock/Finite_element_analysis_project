# M7.5.50 — Assessed-finding to decision-frame admission contract

**Branch:** `stage1/section-uuids`  
**Status:** M7.5.50a authorization/provenance, M7.5.50b fail-closed admission, and M7.5.50c Git-object source-scope inventory are implemented and exact-source CI validated in [run 46443463157](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46443463157) against `d489f897b6f6c0672d5913b23bb10841ef6dd770` (277 tests across 24 invocations); verifier-issued, non-copyable in-process capabilities protect signed authorization, verified candidate assessment, source-scope and admission receipts; admission requires current policy/root-trust validity and exact scope/coverage-plan binding; the positive admission path is exercised with typed test fixtures only, not a production live signed-assessment/persisted-evidence campaign; M7.5.50d immutable decision-frame builder and focused structural tests passed exact-source CI in [run 46446457499](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46446457499) (277 tests across 24 invocations)  
**Prerequisites:** M7.5.47 positive graph-rule evaluation; M7.5.48 non-authoritative candidate materialization; M7.5.49 explicit candidate assessment

## 1. Purpose and strict state boundary

M7.5.49 produces an attributable assessment record. It does not create an authoritative finding and does not authorize remediation. M7.5.50 defines the admission boundary for a later decision-analysis subsystem.

The intended state progression is:

`GRAPH_MATCH → FINDING_CANDIDATE → ASSESSED_CANDIDATE → ADMISSION_EVALUATION → DECISION_FRAME → ALTERNATIVES → FEASIBILITY → PREFERENCE_ANALYSIS → APPROVED_PLAN → APPLIED_PATCH → VERIFIED_REPAIR`

These states are distinct. No transition is implied by a non-empty object, a positive graph match, an assessment existing, or a high score.

M7.5.50 may define and test admission evaluation and decision-frame construction only. It does not implement alternatives, scoring, plan approval, source mutation, or repair.

## 2. Admission outcomes

The admission evaluator must return one of the following explicit outcomes:

- `ADMITTED_WITHIN_DECLARED_SCOPE`: a valid `CONFIRMED_WITHIN_DECLARED_SCOPE` assessment passes every admission predicate for its exact candidate and evidence snapshot.
- `HELD_DISPUTED`: the assessment decision is `DISPUTED`; no decision frame is created.
- `HELD_UNKNOWN`: the assessment decision is `UNKNOWN`; no decision frame is created.
- `HELD_FOR_REVIEW`: the assessment decision is `NEEDS_REVIEW`; no decision frame is created.
- `REJECTED_BY_ASSESSMENT`: the assessment decision is `REJECTED`; no decision frame is created.
- `BLOCKED_PROVENANCE`: any required identity, digest, snapshot, registry, coverage or evidence binding is absent, stale, inconsistent or unverifiable.
- `BLOCKED_SCOPE_OR_COVERAGE`: the required declared scope or coverage is incomplete, contradictory or outside the assessment's authority.
- `BLOCKED_POLICY`: the assessment authority, policy version, decision vocabulary or applicable admission policy cannot be verified.
- `UNASSESSED`: no valid assessment is supplied. Absence must never be treated as rejection, confirmation, or a neutral decision.

A held or blocked outcome is a terminal result for that admission attempt. It may be reconsidered only after new evidence or a corrected, newly identified assessment is supplied. The evaluator must not silently repair or overwrite the submitted record.

## 3. Mandatory admission predicates

Admission requires every predicate below. A failure produces a typed blocked/held outcome and a machine-readable reason; it must not be converted into a warning that permits admission.

### 3.1 Decision and authority

- Assessment decision is exactly `CONFIRMED_WITHIN_DECLARED_SCOPE`.
- Assessor identity, authority identity, policy version and declared scope are non-empty and verifiable against the configured authority policy.
- The policy explicitly authorizes the assessor for the relevant rule family and scope.
- Rationale is present and non-empty.
- No conflicting evidence reference or unresolved blocking gap remains.
- The admission policy version is explicit and included in the resulting identity.

A caller-supplied non-empty authority string is not proof of authority. Authority verification must be performed against a separately supplied, versioned policy/registry; the assessment record cannot authorize itself.

### 3.2 Candidate and evaluation integrity

- Candidate-set schema and digest are valid.
- Candidate identity is recomputed from its canonical payload.
- Candidate is uniquely present in the candidate set.
- Candidate, candidate set, evaluation receipt and matched-subgraph identities agree.
- Rule ID/version, registry digest, query digest and evaluation digest are mutually consistent.
- The evaluation has positive polarity and retains the explicit non-authority flags; no negative inference, semantic acceptance, obligation satisfaction or finding creation is inferred.
- Matched node/edge identities and source references remain bound to the evaluated subgraph.

### 3.3 Snapshot and provenance integrity

The admission input must bind, and independently verify where applicable:

- immutable source snapshot/revision identity;
- v2 graph snapshot identity and digest;
- projection verification identity and verifier result;
- candidate-set and evaluation digests;
- rule registry identity/digest and rule version;
- coverage manifest identity, digest and registry identity/digest;
- required evidence references, source object identities and content digests;
- assessment identity/digest and assessment policy version.

All components must refer to the same compatible source and graph snapshot lineage. A valid digest proves identity of the encoded payload, not truth, authority, freshness or compatibility; each of those properties requires its own check.

**M7.5.50a implementation update — coverage receipt binding:** the graph-rule evaluation receipt now carries the exact `coverage_manifest_id`, `coverage_manifest_sha256`, `coverage_registry_id`, `coverage_registry_sha256`, and `rule_coverage_plan_sha256` from the installed projection. The evaluation receipt digest covers these fields. Receipt validation rejects missing identifiers and malformed digest fields. The candidate assessment copies all five values from that digest-verified evaluation receipt into its own canonical payload, so `assessment_sha256` now commits to the coverage identity and registry provenance. A focused test checks exact field equality between the evaluation and assessment receipts.

This closes the **identity-binding omission** in the M7.5.49 assessment payload; it does not independently re-open and verify the coverage manifest against the underlying obligation records. A digest establishes payload identity, not truth, authority, freshness, or completeness. A subsequent M7.5.50a implementation adds a separate externally pinned assessment-policy loader, Ed25519 signed-assessment verifier, exact graph-rule registry/decision/scope grants, canonical repository-relative scope definitions, and the `verify_signed_graph_rule_candidate_assessment` consumer. That consumer reconstructs the assessment from the exact candidate set before accepting the signed authorization receipt. It now requires exact equality between the assessment scope, the claim scope and the verified coverage-manifest scope; it also checks every candidate source-reference path against the policy-pinned canonical scope. The verifier re-derives the rule-coverage plan from the built-in registry and checks the manifest identity, digest and complete expected-obligation universe. A CONFIRMED assessment additionally requires persisted assurance and epistemic stores and calls the existing epistemic coverage evaluator. However, the current CI fixture does not exercise a successful complete-source, persisted-evidence CONFIRMED path, and the verifier does not establish exhaustive source-inventory accounting or completeness of the caller-selected rule set. See the [M7.5.50a signed assessment trust-policy contract](AE-32C-M7.5.50a-Signed-Assessment-Trust-Policy-Contract.md), the [authority and canonical-scope infrastructure audit](AE-32C-M7.5.50a-Authority-and-Scope-Infrastructure-Audit.md), and the [exact-source coverage-binding validation record](AE-32C-M7.5.50a-Validation-Record-46381903433.md). The signed-assessment consumer's exact-source validation is recorded in [M7.5.50a Validation Record 46402024405](AE-32C-M7.5.50a-Validation-Record-46402024405.md). The [M7.5.50b fail-closed admission evaluator contract](AE-32C-M7.5.50b-Fail-Closed-Admission-Evaluator-Contract.md) records the current non-admission gate. Its exact-source validation is recorded in [M7.5.50b Validation Record 46405813371](AE-32C-M7.5.50b-Validation-Record-46405813371.md). The subsequent claim/scope/coverage binding validation is recorded in [M7.5.50a Validation Record 46404290475](AE-32C-M7.5.50a-Validation-Record-46404290475.md).

### 3.4 Scope and coverage

- Scope identity is resolved to a canonical, versioned scope definition.
- The candidate's required evidence kinds and coverage dimensions are compared with the verified coverage manifest.
- Every required dimension is complete for the exact declared scope, or an explicit, independently verified scope-exclusion proof establishes why an excluded region is irrelevant to this claim.
- Exclusions are not inferred from missing observations, extractor silence, graph absence or a caller-provided list.
- Evidence gaps and limitations are retained in the admission record.
- Confirmation is not broadened beyond the candidate's declared scope.

A confirmed candidate is only confirmed within that exact declared scope. It is not a repository-wide completeness claim or a scientific correctness claim.

## 4. Decision-frame structure

An admitted decision frame is an immutable, deterministic record. Its minimum fields are:

- schema/version and deterministic `decision_frame_id`;
- admission outcome and admission-policy identity;
- candidate ID, candidate-set digest and assessment digest;
- rule ID/version, rule-registry digest and graph-rule evaluation digest;
- matched-subgraph digest and exact matched node/edge IDs;
- source snapshot/revision identity;
- graph snapshot v2 identity/digest and projection-verification identity;
- coverage manifest and registry identities/digests;
- declared scope ID/version and explicit scope boundary;
- required evidence kinds/dimensions and bound evidence references;
- assessor, authority and assessment-policy identities;
- finding claim, polarity and severity as declared by the rule/candidate;
- known limitations, exclusions, residual uncertainty and non-claims;
- decision objective placeholder, explicitly marked `UNSPECIFIED` until a later contract defines it;
- creation provenance and canonical frame digest.

The frame must not invent a finding ID or mutate the authoritative finding ledger. It is a decision-analysis context derived from an assessed candidate, not an authoritative finding-ledger entry.

## 5. Freshness, replay and invalidation

Admission is bound to immutable source and graph snapshots. If any bound source, graph, rule registry, coverage manifest, evidence object, assessment, authority policy or admission policy changes, the prior admission/frame is stale for the changed context.

- Re-evaluation creates a new admission record and, if eligible, a new frame identity.
- A stale frame cannot be silently rebound to a newer snapshot.
- Identical canonical inputs and policy versions produce identical deterministic identities.
- Mapping insertion order must not affect identity.
- Wall-clock timestamps may be attached as external audit metadata but are excluded from deterministic identity.
- Duplicate inputs must not create contradictory frames or mutate existing records.
- Replay must verify the original inputs and reproduce the same admission result.

## 6. Separation from decision optimization and repair

M7.5.50 does not select a repair. A decision frame is only the bounded context in which a later subsystem may formulate a finite alternative set.

Later stages must preserve the following order:

1. Generate a finite, typed alternative set from a versioned catalogue.
2. Declare whether generation is exhaustive within a bounded domain, heuristic, truncated, unsupported or empty.
3. Evaluate hard constraints before any preference scoring.
4. Keep evidence strength/provenance separate from preference criteria.
5. Record criterion types, units, direction, normalization, missing-data behavior, uncertainty and provenance.
6. Use a declared decision method appropriate to the available probability/utility information.
7. Preserve Pareto-incomparable alternatives rather than inventing a winner.
8. Report sensitivity, rank instability and search limitations.
9. Require explicit human approval before any future patch application contract can execute.

No automatic action catalogue execution, ranking, approval, patch generation, source writes, finding-ledger mutation or repair is enabled by M7.5.50.

## 7. Required adversarial and structural tests

### Admission and state-machine tests

- `CONFIRMED_WITHIN_DECLARED_SCOPE` with all verified predicates admits exactly one frame.
- `DISPUTED`, `UNKNOWN`, `REJECTED` and `NEEDS_REVIEW` each produce their corresponding non-admitted outcome and no frame.
- Missing assessment yields `UNASSESSED`.
- Unknown decision strings and malformed assessment schemas are rejected.
- A caller cannot force admission by setting an outcome field or a boolean such as `eligible=true`.

### Provenance and tamper tests

- Candidate, candidate-set, evaluation, match, assessment, coverage, registry, source, graph and projection-verification digest tampering is rejected.
- Candidate from a different source or graph snapshot is rejected.
- Assessment and coverage receipts from different snapshots are rejected.
- Missing coverage-manifest identity or registry digest is rejected.
- Stale authority or admission-policy versions are rejected.
- Evidence references not bound to the candidate and verified source snapshot are rejected.
- A self-consistent digest over fabricated or incomplete payload does not bypass semantic binding checks.

### Scope and evidence tests

- Incomplete required coverage blocks admission.
- An unverified scope exclusion cannot satisfy a coverage requirement.
- Extractor silence or graph absence cannot be treated as negative evidence.
- A confirmed candidate cannot be widened to a broader scope.
- A residual gap marked non-blocking must have a policy-defined reason and remain visible in the frame.
- Conflicting evidence blocks confirmation/admission unless a separately versioned adjudication policy resolves the conflict with explicit provenance.

### Determinism, replay and side-effect tests

- Canonical mapping-order permutations produce identical frame IDs.
- Any changed bound digest produces a different frame ID or a stale-input rejection.
- Repeated identical admission is idempotent.
- No admission attempt mutates source, graph, v1/v2 manifests, coverage, candidate set, assessment input or finding ledger.
- No frame contains `repair_authorized=true`, `obligation_satisfied=true` or an implicit semantic-acceptance flag.
- No LLM output can set the assessment decision, admission outcome, authority result or hard-constraint result.

### Decision-frame content tests

- Every required provenance identity is present and cross-bound.
- Scope, limitations, residual uncertainty and non-claims survive serialization/replay.
- Objective remains `UNSPECIFIED` until a later decision-objective contract supplies it.
- Frame creation does not imply a remediation alternative exists or is feasible.

## 8. Implementation sequence and exit criteria

Implement in separate reviewable steps:

**M7.5.50a — Provenance and authorization contracts:** bind coverage receipt identity; load the assessment policy through the externally pinned root trust configuration; verify signed assessor identity, exact authority/rule/decision grants and canonical scope definitions. The authorization receipt is sealed to successful signature verification and carries policy/root-trust expiry boundaries.

**M7.5.50b — Admission evaluator:** implement the finite outcome vocabulary and fail-closed predicates; require current policy/root-trust validity, exact rule-coverage-plan binding and verifier-issued receipts. Admission results are sealed for downstream consumption. No frame persistence or source mutation.

**M7.5.50c — Git-object source-scope inventory:** reconcile the complete committed-tree inventory, extractor/evidence replay, base and child graph file nodes, coverage denominator and exact canonical in-scope paths. Reject caller-constructed or tampered receipts. Exact-source CI passed; see [M7.5.50c validation record](AE-32C-M7.5.50c-Validation-Record-46443463157.md).

**M7.5.50d — Decision-frame builder:** construct canonical immutable frames only from evaluator-issued, verified admission receipts; add replay, stale-input, determinism and side-effect tests. The builder and focused structural test passed exact-source CI; see [M7.5.50d builder contract](AE-32C-M7.5.50d-Decision-Frame-Builder-Contract.md) and [validation record](AE-32C-M7.5.50d-Validation-Record-46446457499.md). This work must not infer semantic truth or authorize remediation.

**M7.5.50e — Production-shaped end-to-end validation:** add an integration fixture that exercises the real Ed25519 signed-assessment consumer, current externally pinned root/policy configuration, persisted assurance/epistemic stores, Git-object source-scope verifier, admission evaluator and decision-frame builder as one chain. Validate exact-source replay and failure cases; record workflow run, commit SHA, test counts and limitations.

Exit requires all focused adversarial tests and relevant regression checks to pass on the exact source revision. A green compile alone is insufficient. No later remediation milestone is authorized by passing M7.5.50.

## 9. Explicit non-claims

M7.5.50 does not establish scientific validity, FEM equation correctness, physical-model adequacy, numerical convergence, solver correctness, repository-wide completeness, exploitability probability, expected loss, or global optimality of any repair. It establishes only that a particular assessed structural candidate is eligible for a bounded decision-analysis context under explicit, versioned evidence, scope and authority constraints.
