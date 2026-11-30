# AE-32C M7.5.50d — Immutable decision-frame builder contract

**Branch:** `stage1/section-uuids`  
**Status:** exact-source CI passed in [run 46446457499](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46446457499), validating source SHA `48cea0455950ce8303cbed4349fec7a327fb566a`; the focused decision-frame test passed and the full workflow passed 277 tests across 24 invocations.  
**Depends on:** M7.5.50a signed assessment trust, M7.5.50b admission evaluator, M7.5.50c Git-object source-scope inventory.

## 1. Purpose

M7.5.50d constructs a deterministic, immutable decision-analysis frame from one admitted graph-rule candidate. The frame carries the candidate's exact matched structure, signed assessment content, current authority/scope information, coverage identities, source-scope receipt and explicit limitations.

A frame is a bounded context for a later decision-analysis stage. It is not an authoritative finding, a semantic acceptance, a solver choice, a repair recommendation, or authorization to mutate source.

## 2. Required inputs and revalidation

The builder accepts:

- an evaluator-issued `AdmissionEvaluation`;
- a signed-consumer-issued `VerifiedGraphRuleCandidateAssessment`;
- the exact `GraphRuleCandidateSet` from which that assessment was derived;
- a verifier-issued `VerifiedSourceScopeInventory`;
- the current epoch used to recheck authorization validity.

Before constructing a frame it:

1. verifies the admission receipt's in-process capability and canonical digest;
2. requires the outcome to be exactly `ADMITTED_WITHIN_DECLARED_SCOPE`;
3. verifies the signed-assessment consumer capability and current assessor authorization capability;
4. verifies the candidate set again, including its evaluation, rule, claim, coverage and candidate identities;
5. verifies the source-scope receipt capability, internal inventory commitment, counts and receipt digest;
6. recomputes admission at the supplied current epoch and requires exact equality with the supplied admission receipt;
7. binds the selected candidate, assessment payload, rule version/registry, matched subgraph, graph/source snapshots, projection, coverage plan/manifest/registry, policy, canonical scope version and repository identity;
8. requires assessment evidence references to be members of the selected candidate's bound source references.

Missing, expired, malformed, caller-constructed, stale or cross-bound inputs fail closed. The builder does not repair or silently rebind them.

## 3. Frame payload

The canonical frame contains:

- deterministic schema and frame identity;
- admission outcome, reason codes and admission receipt digest;
- candidate and candidate-set identity;
- rule ID/version/registry, graph-rule evaluation and match identity;
- matched-subgraph digest, bindings, exact node IDs and edge IDs;
- candidate severity and claim polarity as declared by the trusted rule/candidate;
- required evidence kinds and coverage dimensions;
- source references and the signed assessment's evidence/conflict/gap references;
- rationale, assessor, signer key, authority and assessment-policy identity;
- claim, proposition and subject identity;
- source snapshot, exact Git commit OID, root-tree OID and complete source-inventory digest;
- base graph and projected graph snapshot identities, graph manifest/content/coverage digests;
- extractor inventory, execution-report and typed-observation-bundle digests;
- projection-verification identity;
- coverage manifest, coverage registry and rule-coverage-plan identities;
- exact canonical scope ID/version/definition digest, include/exclude paths and repository ID;
- source-scope inventory digest, receipt digest and in-scope/excluded/out-of-scope counts;
- candidate limitations, unresolved gaps, conflicting evidence and epistemic/source coverage status;
- decision objective placeholder `UNSPECIFIED`;
- explicit non-claims covering semantic truth, scientific/FEM correctness, solver correctness and repair authorization.

The frame does not invent a finding ID, change the finding ledger, or infer a new proposition.

## 4. Determinism and immutability

The frame ID is the canonical digest of the complete frame payload. Mapping order does not affect identity. The frame is frozen and stores canonical JSON. Verification checks the canonical serialization, digest and verifier-issued in-process capability.

The capability is process-local and prevents ordinary caller construction or dataclass replacement from masquerading as a builder-issued frame. It is not a cryptographic defense against arbitrary code execution inside the trusted Python process. The signed assessor authorization remains cryptographically verified upstream.

## 5. Side-effect boundary

Frame construction is pure with respect to the supplied audit context. It does not:

- persist a frame or alter a store;
- mutate source files, graph snapshots, manifests, evidence or the finding ledger;
- generate or rank alternatives;
- check solver feasibility or invoke a solver;
- approve a remediation plan;
- generate or apply a patch.

A later stage must define alternatives, feasibility, preference analysis, human approval and patch application as separate contracts.

## 6. Adversarial and structural tests

The focused test must prove:

- a matching, current admitted context produces one deterministic frame;
- the exact candidate, matched node/edge IDs and signed evidence references survive serialization;
- canonical scope paths, source-scope inventory identity and coverage provenance are retained;
- the objective remains `UNSPECIFIED`;
- caller-constructed or dataclass-copied admission/frame objects are rejected;
- stale authorization and expired root/policy trust are rejected;
- assessment, candidate, scope, source receipt, coverage-plan and admission mismatches fail closed;
- repeated identical inputs produce the same frame ID;
- frame construction does not mutate candidate set or source-scope receipt.

## 7. Validation boundary and remaining work

The current positive frame test uses a test fixture that issues verifier capabilities directly to isolate the builder's contract and identity checks. It is not a production end-to-end signed-assessment campaign. A production-shaped integration fixture must still run the real Ed25519 signed-assessment consumer, persisted assurance/epistemic stores, source-scope verifier and admission evaluator as one chain.

M7.5.50d does not establish semantic truth, scientific or FEM model adequacy, numerical convergence, solver correctness, repository-wide completeness, or global optimality. Exact-source evidence: [M7.5.50d validation record](AE-32C-M7.5.50d-Validation-Record-46446457499.md). The record distinguishes the typed test fixture from the production-shaped signed-assessment/persisted-evidence integration still required by M7.5.50e.
