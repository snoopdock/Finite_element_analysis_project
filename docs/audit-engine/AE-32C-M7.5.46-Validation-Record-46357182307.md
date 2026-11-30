# M7.5.46 — Two-phase AE-32B projection orchestration validation

**Branch:** `stage1/section-uuids`  
**Implementation revision:** `718754aebb0948a93de0cdbc693991152c2beef5`  
**Workflow run:** [46357182307](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46357182307)  
**Workflow conclusion:** SUCCESS  
**Orchestrator suite:** 6 tests passed

## 1. Implementation

Added `audit_engine/semantic_audit/ae32c/ae32b_projection_orchestrator.py` with an explicit two-phase API:

- `prepare_ae32b_projection(...)` requires deferred AE-32B tools, an immutable source manifest/reader, an explicit assurance claim, explicit rule IDs and a runtime identity. It builds/verifies the v1 base snapshot and derives the rule-coverage plan.
- The caller explicitly creates the `EpistemicCoverageManifest` from obligation assessments. The orchestrator does not infer semantic acceptance or silently resolve unknown obligations.
- `install_prepared_ae32b_projection(...)` derives the extractor inventory and execution report, typed-observation bundle, projection-input envelope, detached projection and v2 child snapshot; then it calls the AE-32B installation boundary, which independently verifies again before publishing the query service.
- A deterministic installation dossier binds the source snapshot, v1 parent, projection input, projection, verifier, v2 child, ledger rebind and final graph fingerprint.

## 2. Exact-source tests

All 6 tests passed:

- complete two-phase orchestration installs a verified graph and returns a dossier;
- dossier identity is deterministic across independent replays;
- non-deferred AE-32B tools are rejected;
- invalid/missing coverage fails without partial installation;
- replacing the prepared base graph object is rejected;
- scope exclusions require explicit non-empty path/reason pairs.

The full M7.5 workflow also passed the existing projector, independent verifier, v2 snapshot, AE-32B integration and investigator provenance suites.

## 3. Safety boundary

The orchestrator is explicit and opt-in. It requires the caller to choose the claim, rules and coverage assessments. It does not choose scope exclusions, infer acceptance, change the source denominator, mutate v1 snapshots/ledgers, enable persistence/publication/repair, or validate scientific content.
