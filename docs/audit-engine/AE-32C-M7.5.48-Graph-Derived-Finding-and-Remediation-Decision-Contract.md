# M7.5.48 — Graph-derived finding and remediation-decision contract

**Branch:** `stage1/section-uuids`  
**Status:** non-authoritative finding-candidate materializer passed exact-source CI; triage and remediation remain unimplemented  
**Prerequisites:** M7.5.47 positive graph-rule evaluator

## 1. Purpose and separation of states

M7.5.47 returns deterministic graph-pattern matches with source-bound matched subgraphs. A match is evidence of represented graph structure. It is not, by itself, a finding, a violation, a satisfied obligation, a remediation decision, or permission to edit source.

The next decision layer must preserve these separate states:

`GRAPH_MATCH → FINDING_CANDIDATE → ASSESSED_FINDING → DECISION_FRAME → RANKED_ALTERNATIVES → APPROVED_PLAN → APPLIED_PATCH → VERIFIED_REPAIR`

Transitions require explicit contracts and evidence. No stage may be silently inferred from the previous one.

## 2. Formulate a finding as a bounded decision problem

A decision frame is anchored to the matched violation region and its graph dependencies. It records:

- the rule evaluation and exact matched subgraph;
- source snapshot, v2 graph snapshot and source references;
- the finding claim and its polarity;
- declared scope, coverage status and unresolved evidence gaps;
- whether the problem is local/decomposable or systemic;
- decision objective, hard constraints and decision authority.

An incomplete or unsupported graph evaluation cannot be upgraded to an assessed finding merely because it produced a match. Evidence strength and provenance remain separate from remediation preference scores.

## 3. Generate finite typed alternatives

Alternatives come from a versioned action catalogue, not open-ended LLM invention. Initial action classes may include:

- local rewrite (e.g. remove or re-anchor a specific graph relation);
- containment (e.g. isolate a declared subgraph or add a policy boundary);
- defer/monitor/escalate (preserve the residual and request human review).

Each action definition records stable ID/version, parameter schema, preconditions, graph/source effects, expected postconditions, hard constraints, reversibility, approval requirements and verification procedure.

A candidate set is finite only when action types, parameter domains, target scope and composition depth/count are bounded. Candidate-generation status must be one of:

- `EXHAUSTIVE_WITHIN_DECLARED_DOMAIN`;
- `HEURISTIC`;
- `TRUNCATED`;
- `UNSUPPORTED`;
- `NO_CANDIDATES`.

Optimization over a heuristic or truncated set means “best candidate found in the explored set,” not globally optimal repair. If no safe candidate is found, report “no safe candidate found within the searched set/bound,” unless a completeness proof supports the stronger claim.

## 4. Feasibility before preference

Hard constraints are evaluated before scoring. A candidate that violates a mandatory safety, compatibility, scope, authorization or schema constraint is infeasible; a high benefit score cannot compensate for that violation.

Preference criteria are typed and separately documented. Possible criteria include:

- risk reduction;
- blast radius and dependency impact;
- reversibility;
- engineering cost and approval latency;
- policy conformance;
- evidence strength as a decision-context attribute, not a substitute for the preference score.

For each criterion, record its type (hard constraint, ordinal category, ratio-scale cost, calibrated probability, expert judgment or proxy), units, direction, normalization, evidence source, uncertainty and missing-value behavior. Missing data must not silently become zero risk or neutral preference.

Graph descriptors such as reachability, centrality, degree, path count and analyzer agreement are structural measurements. They are not probabilities of exploitability or expected loss unless separately calibrated for that target and population.

## 5. Quantification and selection

MCDA/weighted sum, expected utility and minimax regret are optional decision methods, not a mandatory combined stack. Select a primary method based on the decision structure, probability quality, risk preference and computational budget.

- Weighted sum requires declared scales, normalization, weights, hard constraints and sensitivity analysis.
- Expected utility requires outcome scenarios, probability provenance and explicit utility/risk preferences.
- Minimax regret requires a declared scenario set and regret calculation; its result is conditional on that set.
- Pareto analysis may expose incomparable alternatives; it does not select a unique answer by itself.

Record the ranked alternatives, runner-up, score margins, tie-breaking, sensitivity to plausible weights/uncertainties, and any rank instability. A stable ranking is robustness over the tested perturbations, not proof that criteria are complete or objectively correct.

## 6. Composition and conflict

Repairs that are individually feasible may conflict when composed. Candidate plans must detect overlapping source spans, incompatible preconditions, shared invariant violations and order dependencies. The plan must be evaluated as a whole, or actions must be applied sequentially with revalidation after each step. Independent scores must not be assumed additive without a justified model.

## 7. LLM role and authority

Under the existing ABSTAIN-only invocation policy, an LLM may annotate a held residual, identify evidence gaps or structure arguments about already declared alternatives. It must not enable a case, change a pre-declared ranking, invent candidate actions, or override hard constraints.

A broader pre-decision critique or provisional-ALLOW veto is a different invocation policy and requires its own explicit contract and tests. Model confidence is metadata unless calibrated for the specific use.

No automatic remediation is enabled by this contract. The first implementation boundary is `audit_engine/semantic_audit/ae32c/graph_rule_finding_candidates.py`: it creates deterministic candidate records from verified positive matches, without creating findings or changing the finding ledger. M7.5.49 adds a separate explicit assessment step; see `AE-32C-M7.5.49-Finding-Candidate-Assessment-Contract.md` and `AE-32C-M7.5.49-Validation-Record-46358510850.md`. Its five-test suite passed in [run 46358245297](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46358245297), on commit `c9db5741e9c3568cb738c24205a75d8beda336b3`; see `AE-32C-M7.5.48-Validation-Record-46358245297.md`.

## 8. Decision record and transactional repair

A decision dossier binds:

- source snapshot and v2 graph snapshot IDs;
- graph-rule evaluation ID, rule registry digest and matched subgraph digest;
- finding ID/version, scope, coverage and evidence references;
- candidate catalogue/generator versions and candidate-set completeness;
- all candidates, rejected candidates and rejection reasons;
- hard-constraint results;
- raw and normalized criteria, weights, uncertainty and objective version;
- solver identity/version/status/bounds/gap if a formal solver is used;
- selected plan, human approval and authority;
- source diff/patch hash and exact target snapshot;
- application outcome, postconditions, re-audit result and rollback state.

Use explicit action states such as `PROPOSED`, `SELECTED`, `APPROVED`, `APPLIED`, `VERIFIED`, `REJECTED`, `STALE`, `FAILED`, `ROLLED_BACK` and `UNRESOLVED`. “Applied” does not mean “fixed”; only configured postconditions and re-audit passing for the pinned artifact qualify as verified repair.

If the source snapshot changes, reject or regenerate the plan. Do not apply a stale patch by matching names or approximate locations alone. Verification must inspect the actual written artifact, rebuild/reconcile the graph, and rerun impacted rules. A failed write or failed re-audit must not leave partially committed authoritative state.

## 9. Required acceptance tests

- a high-scoring candidate that violates a hard constraint is rejected before ranking;
- unknown criterion data is not imputed as zero or neutral;
- criterion units, normalization, weights and missing-value policy are part of the decision digest;
- weight/scenario perturbations expose rank reversal and fragile rankings;
- a Pareto-incomparable pair is not forced into a unique winner without an explicit decision rule;
- candidate generator truncation produces `CANDIDATE_SET_INCOMPLETE`;
- no safe candidate within a bounded search is not reported as proof that no safe repair exists;
- two individually valid repairs that conflict when composed are rejected or ordered/revalidated;
- a plan bound to one source snapshot is rejected after a conflicting source change;
- failed patch application or post-repair audit triggers rollback and verifies restoration of the pre-image;
- the dossier distinguishes proposed, selected, approved, applied and verified;
- LLM output cannot change the declared ranking or bypass hard constraints.

## 10. Scientific and domain boundary

This decision layer concerns repository software/execution semantics and source changes. It does not validate FEM equations, physical assumptions, discretization, numerical convergence, solver correctness or literature claims. Formal solver use, if later added, proves properties of the encoded model and constraints only; it does not prove that the model captures the intended repository semantics.
