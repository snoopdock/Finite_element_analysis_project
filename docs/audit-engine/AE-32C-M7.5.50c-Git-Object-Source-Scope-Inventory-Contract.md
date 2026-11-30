# AE-32C M7.5.50c — Git-object source-scope inventory contract

**Branch:** `stage1/section-uuids`  
**Status:** exact-source CI passed in [run 46443463157](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46443463157), validating source SHA `d489f897b6f6c0672d5913b23bb10841ef6dd770`; 10 focused source-scope tests and 277 tests across 24 workflow invocations passed.  
**Depends on:** M7.5.50a signed assessment authorization and M7.5.50b admission evaluation.

## 1. Purpose and boundary

M7.5.50c produces a deterministic `VerifiedSourceScopeInventory` receipt by reconciling the exact committed Git tree, the extractor/evidence chain, and the base and projected graph snapshots against one externally authorized canonical assessment scope.

The verifier is structural. It proves that every source unit inside the declared scope is represented by the expected committed Git object and matching graph file node. It does not claim that a graph observation is semantically true, that an extracted dependency is complete in a scientific sense, or that the declared scope itself is the correct scope for a physical problem.

The verifier accepts only the typed AE-32B projection installation, a typed graph-rule candidate set, a canonical scope, and policy identity. It does not accept a caller-supplied `source_scope_verified` boolean.

## 2. Verification sequence

1. **Immutable source identity**
   - Require the Git-object source provider and a verified source manifest.
   - Reconcile source snapshot ID, commit OID, root tree OID and source-inventory digest.
   - The provider's committed tree inventory must agree with the verified source manifest.

2. **Claim, candidate and coverage binding**
   - Require the candidate set to carry the exact installation claim, coverage plan and coverage manifest.
   - Recompute candidate-set identity and bind its evaluation to source snapshot, graph snapshot, projection verification, claim, scope, coverage plan and coverage manifest.

3. **Evidence replay**
   - Reverify the source extractor inventory.
   - Reverify the extractor execution report against immutable Git-object bytes.
   - Reverify the typed observation bundle against the same source manifest, inventory, execution report and Git-object reader.

4. **Independent graph verification**
   - Independently verify the graph snapshot v2 manifest, envelope, base graph, projected graph, projection manifest and evidence report.
   - Require the independent projection-verification receipt to match the installation receipt.
   - Require the base and child graph manifests to bind the same source snapshot and source-inventory digest.

5. **Coverage denominator**
   - Require graph coverage status `COMPLETE_WITH_DECLARED_EXCLUSIONS`.
   - Require the graph source-unit denominator to equal the complete committed-tree entry count and `unaccounted_count == 0`.
   - Require base and child coverage digests to match and require the source-coverage denominator-preservation authority flag.

6. **Exact in-scope reconciliation**
   - Require the extractor inventory path set to equal the Git-tree path set.
   - Compare path, mode, object type, Git object OID and content SHA-256 between Git and extractor inventory.
   - Reject non-canonical Unicode (non-NFC), path aliases, case-fold collisions, Windows reserved device names, trailing dot/space and colon aliases for in-scope paths.
   - Require every in-scope entry to be a regular Git blob (mode `100644` or `100755`).
   - Stream and verify the full Git blob against its Git object OID and SHA-256; reject LFS pointer payloads whose external payload is not verified.
   - Require a matching represented source-coverage row with exact mode, object type, Git OID and content digest.
   - Require the same `file:<path>` node in both base and projected graphs, with matching content SHA-256.
   - Require the base and child graph file-node path sets to equal the canonical in-scope source path set exactly.

## 3. Receipt contents

The immutable receipt binds:

- source snapshot, commit and root tree identities;
- complete source-inventory digest and total entry count;
- in-scope, explicitly excluded and outside-scope counts;
- deterministic in-scope inventory digest and source-unit tuples;
- policy ID/digest and scope ID/version/definition digest;
- repository and claim identities;
- candidate-set, rule and rule-coverage-plan identities;
- coverage-manifest digest;
- extractor inventory, execution report and typed observation bundle digests;
- base and child graph snapshot identities;
- graph manifest, graph content and graph coverage digests;
- projection-verification identity;
- explicit `source_scope_verified = true` and receipt digest.

M7.5.50b accepts this receipt only when its verifier-issued in-process capability and digest are valid and its source, claim, candidate-set, rule, rule-coverage-plan, graph, projection, coverage, policy, scope and repository identities match the verified assessment authorization. The digest is an integrity commitment, not an authenticity proof. The capability prevents a caller from supplying a merely self-constructed dataclass as if the verifier had run; it is process-local and is not a cryptographic defense against arbitrary code execution inside the trusted Python process.

## 4. Fail-closed object handling

An in-scope source unit is not counted as represented unless it is a readable regular-file Git blob with matching bytes and graph representation.

- Symlinks (mode `120000`) are not regular source blobs and are rejected in scope.
- Gitlinks/submodules (mode `160000`) are pointers to another repository and are not recursively verified by the superproject reader; they are rejected in scope.
- Git LFS pointer blobs are rejected unless the actual LFS payload is separately verified; this milestone does not fetch or trust external LFS payloads.
- Missing, truncated, unreadable or hash-mismatched blobs fail verification.
- Path aliases and platform-dependent path spellings fail verification where they could affect the canonical scope.

Out-of-scope and explicitly excluded entries remain visible in the complete source-inventory counts and digest. They are not represented as in-scope graph source units.

## 5. Admission interaction

A confirmed assessment with complete, ledger-consistent epistemic coverage can reach `ADMITTED_WITHIN_DECLARED_SCOPE` only when the exact source-scope receipt matches its signed assessment authorization and persisted coverage identities.

Admission is not approval to remediate. It does not create alternatives, select or invoke a solver, approve a plan, generate a patch, or mutate the repository. Those require separate contracts and gates.

The positive admission integration test exercises the receipt-to-assessment identity binding. It uses typed test receipts; it is not an end-to-end production assessor-signature or live persisted-evidence campaign.

## 6. Validation and remaining work

The current source-scope suite tests exact Git inventory and base/child graph-node reconciliation, claim-scope mismatch, empty scope, missing base-graph representation, candidate-set tampering, Git object identity rebinding, portable path aliases, rejection of caller-constructed receipts, rehashed source-unit tampering, and positive/negative admission receipt binding including rule-coverage-plan rebinding.

The following adversarial cases remain candidates for dedicated integration fixtures: actual committed symlink and gitlink entries in an in-scope repository; an LFS pointer blob; a deliberately missing/corrupt Git object; and paired case-fold/Unicode alias paths in the same committed tree. Their production handling is fail-closed in the verifier/provider path, but the current focused fixture does not yet independently exercise every object class.

Exact-source evidence: [M7.5.50c validation record](AE-32C-M7.5.50c-Validation-Record-46443463157.md). The validation record distinguishes the typed test integration from a production live signed-assessment/persisted-evidence campaign.

## 7. Non-claims

This contract does not establish semantic truth of observations, scientific adequacy of the FEM model, correctness of equations, numerical convergence, solver correctness, global repository audit completeness, or correctness/exhaustiveness of the externally declared scope. A structurally complete receipt is only a claim-relative source and graph representation guarantee.
