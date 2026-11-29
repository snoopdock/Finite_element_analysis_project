# AE-32C M7.5.33 — Quantified Remediation Candidate Decision

**Disposition:** Decision contract implemented and exact-source validated  
**Branch:** `stage1/section-uuids`  
**Validated implementation/test revision:** `ffefcb4cae7910c68ed2198004e039725fc02819`  
**Validation:** [AE-32C source/graph workflow 46221673114](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46221673114) — success; [five-backend conformance 46221673079](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46221673079) — success, all five backend jobs and aggregate summary passed  
**Authority:** candidate evaluation only; no repair authorization, source mutation, commit, release or production approval

## 1. Design basis

This milestone implements Note 004's separation of:
1. candidate generation and candidate-space coverage;
2. hard-constraint feasibility; and
3. preference comparison among feasible candidates.

The optimizer's universe is the candidate set actually supplied. A complete result can claim a selection only within the explicitly declared finite candidate domain and its stated generator/completeness basis. It cannot claim that the real repository has no other repair or that the chosen candidate is globally best outside that domain.

The implementation also follows Note 005's solver boundary: the solver can optimize only a declared objective over a faithful encoding. M7.5.33 does not activate CP-SAT/MILP or an external solver. The first implementation uses deterministic direct evaluation over a bounded supplied list; solver-backed optimization is a later adapter decision and must retain its native status, objective/bounds/gap, model digest, parameters and independent validation where available.

## 2. Implementation

### 2.1 New module and public API

File: `audit_engine/semantic_audit/ae29/remediation_decision.py`

Exported from `audit_engine.semantic_audit.ae29`:
- `REMEDIATION_DECISION_SCHEMA`;
- `REMEDIATION_CANDIDATE_SPACE_SCHEMA`;
- `RemediationDecisionError`;
- `seal_candidate_space(...)`;
- `evaluate_remediation_candidates(...)`;
- `verify_remediation_decision(...)`.

Schemas:
- `ae29/remediation-candidate-space/v1`;
- `ae29/remediation-decision/v1`.

The decision is content-addressed and replayable from the sealed candidate-space input, the declared primary decision rule, and any supplied sensitivity scenarios.

### 2.2 Source and handoff binding

Every candidate-space manifest binds:
- M7.5.32 deterministic handoff digest;
- AE-32C source snapshot ID;
- AE-32C graph snapshot ID;
- finding-ledger digest;
- decision ID and candidate-generator identity/version.

Each candidate binds:
- its exact AE-29 base snapshot digest;
- an action-manifest digest;
- one or more target finding IDs;
- typed action descriptions, target paths, parameters, preconditions and expected postconditions;
- hard-constraint results and evidence references;
- measurements for every declared criterion.

The action-manifest digest is recomputed from the canonical action list. A changed action cannot be hidden behind an unchanged digest.

### 2.3 Candidate-space coverage

The generator declaration includes:
- generator ID and version;
- explicit domain/boundary statement;
- operator IDs, parameter bounds, composition-depth and candidate-count bounds;
- enumerated candidate count;
- generation status;
- completeness basis for an exhaustive declaration;
- truncation reasons and unsupported patterns.

The accepted generation states are:
- `EXHAUSTIVE`: requires an explicit completeness basis, an exact count match and no declared truncation/unsupported patterns;
- `INCOMPLETE`: requires a declared reason such as a budget limit;
- `HEURISTIC`: requires explicit unsupported patterns or other coverage limitations.

For non-exhaustive generation the result is always `CANDIDATE_SET_INCOMPLETE`, even if a unique best candidate exists among explored candidates. That candidate is reported only as `best_candidate_within_explored_set`; `selected_candidate_id` remains null and global optimality remains false.

The manifest's completeness declaration is an input claim bound by a digest, not a proof that the generator implementation is complete. Operator IDs, parameter-domain declaration, candidate-count bound and maximum composition depth are validated against the candidates supplied. The action list is checked against the declared operator domain and composition-depth bound. The generator and its finite-domain enumeration still require independent review and tests. This module validates a candidate-space manifest; it does not yet implement a repository-specific candidate generator.

### 2.4 Hard constraints before preferences

Every candidate supplies a result for every declared hard constraint. The hard-constraint registry is bound to an explicit policy ID/version and digest, and every candidate must provide a result for each registered constraint:
- `SATISFIED`;
- `VIOLATED`;
- `UNKNOWN`.

A violated constraint excludes the candidate before any preference score is computed. A high preference score cannot compensate for a hard-constraint failure. An unknown hard constraint produces `NEEDS_REVIEW`, not a pass.

Multi-action candidates also carry a plan-level composition-check record bound to the exact action-manifest digest, checker identity/version and checked action IDs. Unknown composition compatibility requires review. The evaluator validates this receipt's structure and binding; it does not independently execute the composition checker or prove its semantic adequacy. This avoids silently assuming that individually acceptable actions are automatically safe when composed, as required by Note 004 D.8/D.12.

### 2.5 Criterion typing and measurement semantics

M7.5.33 currently accepts:
- `ratio`;
- `ordinal`;
- `expert_judgment`;
- `heuristic_proxy`.

Each criterion must declare:
- ID;
- kind;
- direction (`MAXIMIZE` or `MINIMIZE`);
- unit;
- explicit minimum/maximum scale;
- explicit `MIN_MAX_LINEAR` normalization;
- weight when the selected rule is weighted sum.

An ordinal criterion used in weighted sum must also supply a cardinality justification for treating its ordered categories as an interval-valued utility scale. Declared correlation groups with multiple criteria require an explicit justification; the engine does not infer statistical independence or discover undeclared correlations.

Measurements may be exact numeric values, bounded intervals, or explicitly unknown. Values outside declared scales are rejected. Missing/unknown values are never imputed as zero. A candidate with unknown required measurements cannot be silently ranked as if the missing information were neutral.

Probability-valued criteria are not accepted by this v1 schema. A probability requires a defined target event, population/labels, calibration method, validation period and provenance. Graph centrality, reachability, path counts, analyzer agreement and suspiciousness remain structural/proxy descriptors, not probabilities or expected loss.

### 2.6 Primary decision rules

The caller must select exactly one primary rule.

**PARETO**
- normalizes declared criterion scales and directions;
- uses interval-aware guaranteed dominance (the lower bound of one candidate must be no worse than the upper bound of another across all criteria, with at least one strict improvement);
- returns the Pareto frontier;
- returns `INCOMPARABLE` when multiple candidates remain on the frontier.

**WEIGHTED_SUM**
- requires explicit non-negative weights with a positive total;
- normalizes measurements using the declared scale and direction;
- propagates interval-valued measurements to score intervals;
- does not select a candidate if its lower score bound does not exceed every competitor's upper bound;
- accepts optional, explicit alternative weight scenarios and reports winner stability.

A sensitivity result is only robustness over the supplied scenarios. It is not proof that the tested ranges represent all reasonable stakeholder preferences. If a scenario changes the winner or produces a tie/overlap, the result is not treated as a stable selection.

Expected utility and minimax regret are not implemented in this first decision-contract version. They require explicit outcome scenarios, probability provenance/calibration, utility/risk-preference definitions, and a declared regret reference set. They must not be approximated using heuristic scores or uncalibrated model confidence.

### 2.7 Decision outcomes

The evaluator can report:
- `SELECTED_WITHIN_DECLARED_CANDIDATE_SET`;
- `NO_ADMISSIBLE_CANDIDATE`;
- `CANDIDATE_SET_INCOMPLETE`;
- `INCOMPARABLE`;
- `NEEDS_REVIEW`.

The record preserves per-candidate feasibility, unresolved and excluded sets, explored-set ranking/frontier, sensitivity output and source/handoff identity.

Every output explicitly records:
- `repair_authorized = false`;
- `repository_mutation_authorized = false`;
- `global_optimality_established = false`.

The evaluator does not invoke AE-29's repair proposal, verification or session-transition methods.

## 3. Adversarial tests

Test file: `tests/semantic_graph/test_ae29_remediation_decision.py`

The exact-source workflow [46221673114](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46221673114) passed all 28 decision tests (the full AE-32C source/graph workflow also completed successfully). The tests cover:
1. weighted-sum selection within a complete declared candidate set;
2. a high-scoring candidate rejected by a hard constraint;
3. unknown hard-constraint state;
4. no admissible candidate;
5. incomplete candidate generation;
6. heuristic generation and unsupported scope;
7. Pareto-incomparable alternatives;
8. unknown criterion values not imputed as zero;
9. rank reversal under supplied weight scenarios;
10. missing weighted-sum weights;
11. candidate-space digest tampering;
12. decision replay and output tampering;
13. duplicate candidate identity;
14. unresolved multi-action composition;
15. action-manifest digest verification;
16. AE-29 protected-path exclusion, including mixed-case path variants;
17. rejection of drive-qualified paths;
18. an unresolved criterion preventing an explored-set winner claim;
19. AE-29 snapshot identity binding;
20. target finding IDs restricted to the M7.5.32 handoff;
21. hard-constraint policy-version digest binding;
22. action operator membership in the declared generator domain;
23. candidate-count bound enforcement;
24. composition-depth bound enforcement;
25. min-max normalization invariance under a constant unit shift;
26. explicit justification for declared correlated criteria;
27. decision replay tampering with a changed selected candidate;
28. duplicate candidate identity rejection.

The exact-source workflow includes a dedicated unittest discovery step for this module. It passed at the validated source revision. The separate five-backend workflow [46221673079](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46221673079) also completed successfully: NetworkX, SciPy, python-igraph, graph-tool and the isolated SNAP worker all passed their E.8.5/E.8.8 jobs, and the aggregate conformance gate passed. Evidence artifacts: [NetworkX 15293883826](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46221673079/artifacts/15293883826), [SciPy 15294545847](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46221673079/artifacts/15294545847), [SNAP 15293804061](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46221673079/artifacts/15293804061), [python-igraph 15293908735](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46221673079/artifacts/15293908735), [graph-tool 15294126994](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46221673079/artifacts/15294126994).

## 4. Deliberately deferred

M7.5.33 does not yet:
- implement an automated candidate generator or prove generator completeness;
- define project-wide default criteria, units, scales or stakeholder weights;
- calibrate risk probabilities or expected losses;
- implement expected utility or minimax regret;
- invoke CP-SAT, MILP or an external optimization solver;
- construct a repair proposal or invoke AE-29's controller;
- apply a patch, write to a staging directory or mutate a repository;
- verify the actual source patch, rebuild the graph or perform a post-repair audit;
- establish transaction atomicity or production approval.

No empirical cost, benefit, risk reduction or probability is invented. No universal ranking is established. The repository's graph backends remain alternative computation options selected by problem relevance, not a performance competition.

## 5. Next step — M7.5.34

After exact-source validation, M7.5.34 should add a separately versioned deterministic-decision input path to AE-29's controller. It must preserve AE-28 neural handoff v1 and must not reuse `neural_handoff_sha256` for this deterministic path.

The controller must require:
- a valid M7.5.32 source/finding handoff;
- a replay-verified M7.5.33 decision record;
- a uniquely selected candidate from a complete declared candidate set;
- explicit human/policy approval before any repair proposal is admitted;
- source snapshot and policy-version freshness checks;
- conflict-aware action composition;
- independent verification and mandatory post-repair audit.

A selected candidate remains only a proposal. A staged after-state is not a committed Git tree and cannot receive a new AE-32C source/graph identity until a deliberate Git-tree capture.

**Production approval:** `false`.
