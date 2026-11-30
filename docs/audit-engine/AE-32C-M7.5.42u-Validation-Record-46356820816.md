# M7.5.42u — Detached typed-observation projection validation

**Branch:** `stage1/section-uuids`  
**Validated implementation revision:** `ab7675caeb112217c995cdb7570c95976c3eb99a`  
**Workflow run:** [46356820816](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46356820816)  
**Workflow conclusion:** SUCCESS  
**Projection-input/projector suite:** 12 tests passed

## 1. Initial failure and correction

The first exact-source run, [46346151556](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46346151556), failed in the M7.5.42 projection-input test step.

Static review identified an identity-contract mismatch: the projector required a redundant `path` attribute on the canonical base file node, while AE-32B binds the repository path in the stable node ID (`file:<path>`) and stores the content digest in `attributes.sha256`.

The projector was corrected in commit `aea35dfde1e690da1db10c8b4f4844e1d353baac` to validate the stable node ID and source digest. The corrected module is included in the exact-source successful run recorded above.

## 2. Validation

All **12** projection-input/projector tests passed. The run also passed the 29-test independent projection verifier, 15-test v2 snapshot suite, 5-test AE-32B integration suite and 6-test AE-32C provenance consumer suite.

## 3. Acceptance boundary

M7.5.42u provides a detached, deterministic typed-observation projection. It does not publish a new authoritative graph snapshot, alter the v1 snapshot identity, mutate the finding ledger, activate AE-32B integration by default, or establish semantic acceptance.
