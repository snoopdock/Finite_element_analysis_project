# M7.5.50a — signed assessment authorization validation record

**Branch:** stage1/section-uuids  
**Validated implementation commit:** ece16a09a450a6bded3a932152cd565b6efe8ac0  
**Workflow:** AE-32C M7.5 Epistemic Contracts, Provenance and Assurance Arguments  
**Workflow file:** .github/workflows/m7_5_epistemic_contracts.yml  
**Run:** 46402024405  
**Result:** SUCCESS

## 1. Exact-source validation

GitHub Actions checked out the exact triggering revision:

`ece16a09a450a6bded3a932152cd565b6efe8ac0`

The run completed successfully. The epistemic and AE-32C compilation steps passed. The complete workflow executed **246 tests across 22 test invocations**:

- 21 unittest invocations: 230 tests passed.
- Root trust-configuration pytest regression: 16 tests passed.
- Total: 246 passed; zero failures.

Focused milestone suites:

| Suite | Result |
|---|---:|
| M7.5.49 graph-rule candidate assessment, including signed candidate-consumer integration | 9 passed |
| M7.5.50a assessment trust policy and Ed25519 authorization | 13 passed |
| Existing externally pinned root trust configuration regression | 16 passed |

The workflow installs the declared runtime/test dependencies needed by these suites (`cryptography`, `requests`, `pytest`, and `jsonschema`) before running them. The root trust configuration suite is executed with pytest discovery, not unittest discovery.

## 2. What the tests establish

The validated implementation now:

1. Loads assessment-policy bytes only when their canonical bytes, policy ID, version, repository identity and digest match the externally pinned root trust configuration.
2. Requires unique assessor-to-key and assessor-to-authority bindings.
3. Requires the signer to hold the `graph_rule_assessor` role and remain valid and unrevoked at verification time.
4. Binds authority grants to an exact AE-32C graph rule, rule version, built-in graph-rule registry digest, decision vocabulary and canonical scope ID.
5. Rejects policy tampering, duplicate keys, malformed scope paths, inclusion overlap, exclusions outside included paths, stale/revoked signers, signer substitution, signature tampering and assessment digest tampering.
6. Reconstructs a signed assessment from the exact `GraphRuleCandidateSet`, checks the candidate's rule/version/registry digest against the built-in graph-rule registry, and rejects a signed payload that changes the candidate-set identity.
7. Returns a `VerifiedGraphRuleCandidateAssessment` containing a verified authorization receipt without creating findings or granting remediation authority.

## 3. What remains unproven

This is not completion of all M7.5.50a provenance closure and does not authorize M7.5.50b positive admission.

Still open:

- No deployment assessor key or live assessment-policy artifact has been provisioned; tests use deterministic fixtures.
- The verifier does not establish that a signer key belongs to a particular natural person. That identity enrollment and root-policy provisioning remain deployment responsibilities.
- The current candidate set does not independently expose the claim's canonical scope. The verifier confirms that the signed scope is policy-authorized, but does not yet prove it is equal to or narrower than the verified claim/manifest scope.
- Coverage-manifest and registry identity are bound into the assessment, but the manifest's obligation universe is not independently re-opened and verified at admission.
- No decision-frame admission evaluator, alternatives, solver invocation, repair proposal, approval, patch, or source mutation is enabled.

The unsigned `assess_graph_rule_candidate` function remains a payload constructor. Any consumer that uses it without `verify_signed_graph_rule_candidate_assessment` has not established assessor authorization.

## 4. Disposition

**Disposition: VALIDATED IMPLEMENTATION; ADMISSION BLOCKED**

The signed-assessment trust-policy loader, authorization verifier, exact candidate-set consumer, built-in graph-rule registry binding and adversarial tests passed exact-source CI. The next safe milestone is canonical scope binding to the verified claim/coverage manifest and independent coverage verification. Only after those are closed should the admission evaluator be implemented.

No changes were made to `main`.
