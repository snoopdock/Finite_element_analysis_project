# AE-32C M7.5.39 — Scientific-Correctness-First Direction Reset

## Decision

The audit engine's primary objective is to examine whether the repository is structurally, behaviorally, numerically, and scientifically correct, and to help move it toward correctness through evidence-backed, bounded changes.

It is not being developed primarily as a cybersecurity product, cryptographic ledger service, or high-assurance authorization platform. The recent A4 work has explored a much larger trust and approval architecture than is justified by the user's stated objective. That work is retained as optional infrastructure and historical research, but it must no longer dictate the project's center of gravity.

All project records, including the development checkpoint, remain inside this repository. No external trust repository, external checkpoint authority, or external signing service is required for the current project objective.

## Scope of the repository-local checkpoint

The baseline record is:

`audit_engine/decision_ledger/checkpoints/000001.json`

It records the `stage1/section-uuids` repository state at baseline commit `07f42f11e301127aa2d0a031a2f6ae8a1976a1be`, before the checkpoint file was added. At that baseline, the decision-ledger records directory was empty and unprovisioned.

This is a development and reproducibility reference. It helps later runs state which repository baseline they examined and compare subsequent states. It is not an external trust anchor, does not make the repository tamper-proof, and does not authorize any repair or mutation. The Git commit history already supplies ordinary version history; no additional cryptographic checkpoint machinery is required for this purpose.

## Priority hierarchy from this point forward

### 1. Structural examination

The engine must build a defensible model of the repository rather than merely inventory files or report that adapters exist.

Required examination dimensions include:

- module, package, class, function, and symbol structure;
- imports, call relationships, data flow, configuration flow, and runtime entry points;
- dependency and plugin relationships;
- workflow and build wiring;
- interfaces, contracts, schemas, and cross-module assumptions;
- dead, duplicated, unreachable, disconnected, or dormant components;
- graph completeness, extraction uncertainty, and unsupported language constructs.

A graph edge inferred from names or proximity is not equivalent to a verified call, dependency, or data-flow relation. Reports must distinguish extracted, statically established, dynamically observed, inferred, and unknown relations.

### 2. Behavioral examination

The engine must determine what the repository actually does, not only what its documentation or architecture claims.

Tests should examine:

- observable behavior at public and internal interfaces;
- state transitions and invariants;
- boundary conditions and invalid inputs;
- interactions among modules and adapters;
- error propagation, fallback behavior, and partial failure;
- configuration-dependent behavior;
- concurrency and resource-bound behavior where relevant.

Structural tests and behavioral tests are complementary. A passing input/output example does not prove that the intended internal mechanism was used. Where an adapter claims to use a graph library, solver, or analysis backend, tests must demonstrate that the backend performs the relevant operation and that its result affects the audit in the declared way.

### 3. Scientific and numerical correctness

For scientific-computing code, the audit must examine the correspondence between implementation and the mathematical/physical problem.

Depending on the modeled problem, this includes:

- governing equations and their assumptions;
- units and dimensional consistency;
- coordinate systems, sign conventions, and constitutive relations;
- boundary and initial conditions;
- conservation laws and other physical invariants;
- discretization choices and approximation assumptions;
- mesh dependence, convergence, stability, and conditioning;
- solver tolerances and the interpretation of solver status;
- comparison with analytical solutions, manufactured solutions, established numerical cases, and relevant literature.

The engine must not label a result scientifically correct merely because a solver converged or a test passed. It must state what was checked, against which assumptions and reference, and what remains unverified.

### 4. Evidence-grounded findings

Every material finding should identify:

- the exact repository revision and relevant source locations;
- the structural or behavioral relation being asserted;
- the evidence type and how it was obtained;
- the rule, invariant, scientific assumption, or reference used;
- confidence/uncertainty and known coverage gaps;
- a reproducible procedure for checking the finding.

LLM output remains a bounded, replaceable advisory contribution. It may explain, generate hypotheses, identify missing evidence, or propose candidate investigations. It must not turn unsupported text into a verified graph fact or scientific conclusion. This follows Note 003's harness/model separation and evidence-support requirements.

### 5. Remediation as a constrained engineering decision

Remediation begins only after the finding is sufficiently characterized. The engine should generate a finite, typed set of candidate changes, filter candidates against hard constraints, and then compare feasible candidates using declared preferences and evidence.

It must distinguish:

- feasibility from preference;
- graph descriptors from calibrated risk;
- measured probabilities from scenario assumptions;
- the best candidate found from a globally optimal repair;
- isolated repair validity from compatibility of composed repairs.

The chosen patch must be applied to the actual source representation and then re-examined. A valid abstract plan is not proof that the resulting repository satisfies the intended postconditions. These constraints follow Note 004.

### 6. Formal methods as problem-matched tools

SAT/SMT, CP-SAT/MILP, proof assistants, and counting procedures remain available as alternative computation tools. They are not competitors in a performance contest. Selection depends on the question being asked.

Every formal result must keep separate:

1. validity of the formalization;
2. validity of the solver result;
3. correspondence between the formal instance and the source realization;
4. satisfaction of the postcondition in the resulting repository.

Native solver statuses, limits, bounds, warnings, and checker results must be preserved. A feasible incumbent is not an optimum; a proof about an encoding is not automatically a proof about the repository. This follows Note 005.

### 7. Self-examination and measured improvement

The engine may examine its own rules, graph extractors, adapters, and proposed changes, but self-examination must remain bounded and independently evaluated.

A development cycle must distinguish:

- fixed point;
- cycle detected;
- no progress;
- budget exhausted;
- failed cancellation;
- error;
- confirmed improvement.

Safety/admissibility and measured improvement are separate claims. A change that preserves invariants is not necessarily better; a benchmark score increase does not excuse a scientific or structural regression. Evaluation must preserve the baseline, protected metrics, test denominator, evaluator version, and relevant uncertainty. These requirements follow Note 006.

## Immediate implementation direction

The next engineering milestone should not extend the approval ledger or add more cryptographic machinery. It should produce a **repository examination capability assessment** on `stage1/section-uuids`:

1. Inventory the current structural-analysis pipeline and its actual extraction sources.
2. Trace how the extracted structure becomes graph nodes and edges.
3. Identify which relationships are statically established, dynamically observed, inferred, or missing.
4. Trace at least one representative path from repository entry point through analysis to a reported finding.
5. Inspect the graph-library adapters and prove, with behavior and structure tests, whether each backend performs real work or is only installed/wired superficially.
6. Identify the gaps that prevent the engine from making defensible behavioral and scientific-correctness claims.
7. Propose the smallest high-value implementation increment and its acceptance tests.

The assessment must be specific to the current branch and cite source paths, symbols, tests, and workflows. It must not compare branches; `stage1/section-uuids` remains the implementation branch and `main` remains untouched.

## What is deliberately paused

Until a concrete scientific or operational requirement justifies them, do not add:

- external checkpoint services or trust repositories;
- more signature, attestation, quorum, or key-rotation layers;
- a production repair writer or privileged mutation workflow;
- additional ledger transaction machinery;
- security controls whose only demonstrated benefit is defending against a hypothetical repository attacker.

Existing A4 code is not deleted. It remains optional, isolated infrastructure, and the existing SQLite AE-29 interfaces remain supported. The project should avoid expanding that subsystem unless it directly enables reproducible scientific examination or a clearly required future collaboration workflow.

## Acceptance criterion for the direction reset

This reset is successful only when subsequent work increases the engine's demonstrated ability to answer questions such as:

- What does this repository contain, and how are its components connected?
- Which connections are proven by source analysis, and which are inferred?
- What behavior occurs for a defined input and execution path?
- Does the implementation satisfy its stated mathematical and physical assumptions?
- Which tests or independent reference cases support that conclusion?
- What specific change would improve correctness without violating other requirements?
- Did the resulting change actually improve the protected outcomes?

More elaborate recordkeeping is not itself progress against these criteria.

## Repository state

- Implementation branch: `stage1/section-uuids`.
- Baseline commit recorded in the local checkpoint: `07f42f11e301127aa2d0a031a2f6ae8a1976a1be`.
- Checkpoint file is stored inside the repository.
- No external checkpoint or signing authority is required.
- No source-code behavior was changed by this direction-setting document.
- No repair execution or repository mutation authority was enabled.
