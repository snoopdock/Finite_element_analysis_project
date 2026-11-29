# AE-32C M7.5.38-A1 — Source and Packaging Boundaries

**Status:** Implemented and CI-validated  
**Branch:** `stage1/section-uuids`  
**Validated implementation revision:** `455d064e9145569d08f2656cf954f0c23af5a071`  
**Graph/source workflow:** [Run 46252832110](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46252832110)  
**Repair execution:** Disabled

## 1. Repository inspection findings

The AE-32C source snapshot manifest is a full Git-tree inventory. It records every tracked tree entry and content digest; it does not itself decide which files become semantic source units.

The graph projection uses AE-32B `RepositoryEvidenceTools`, which in turn uses AE-32A `audit_repository`. Before this change, the scanner selected text files by suffix and its generic runtime/generated exclusions. There was no explicit rule for the new operational ledger-record directory.

The graph coverage builder already distinguishes files that are represented, excluded by evidence inventory, outside declared source scope, and unaccounted. Therefore ledger data can remain in the full Git source inventory while being excluded from semantic ingestion.

The M7.5.12 source/extractor inventory independently classifies every entry from the verified source manifest. It supports explicit scope exclusions, but had no mandatory default exclusion for decision-ledger records.

The project uses setuptools through `pyproject.toml`. No `MANIFEST.in` existed before this change.

## 2. Implemented boundary

The mandatory exclusion is:

`audit_engine/decision_ledger/records/`

The scanner records matching paths with status `declared_excluded_decision_ledger_record` and does not read their payloads into the semantic evidence index. The ledger package, Python implementation, and schemas remain eligible for normal source inspection.

The source/extractor inventory retains every matching path as a source-unit row with classification `DECLARED_EXCLUDED`, a fixed reason, and no executable extractor candidate. This is a source-scope exclusion, not deletion from the verified Git tree inventory.

The graph coverage tests assert that a ledger record remains in `source_unit_count`, receives an explicit excluded status, and does not become unaccounted.

## 3. Packaging boundary

The setuptools configuration explicitly includes the versioned ledger schema and excludes operational records from package data.

`MANIFEST.in` includes the schema JSON and prunes `audit_engine/decision_ledger/records/` from source distributions.

The packaging test builds both wheel and source distribution, then checks that the schema is present and that no operational records path is present. Both packaging tests passed in run 46252832110.

## 4. Tests and workflow evidence

Run 46252832110 completed with conclusion `success`. The following steps all completed successfully:

- M7.5.38 source and ledger-boundary tests.
- M7.5.12 source inventory tests.
- AE-32C graph snapshot identity and coverage unit tests.
- Wheel and source-distribution packaging boundary tests.
- Git-object source provider tests.
- Git LFS payload provenance and recursive submodule LFS accounting tests.
- Source identity verification before and after graph projection.
- Graph snapshot capture and artifact publication.

The uploaded artifact is `ae32c-source-graph-snapshot-46252832110-1` (artifact ID `15306563327`), with SHA-256 `fdc0b67d9ea641ae2c9d02c86da866684637c85788b092c9e0687593436de72d`.

## 5. Captured source/graph result

The source manifest reports 2,217 Git-tree entries and source snapshot ID:

`3b0bdd8c8366839b57171596ba8dc27e690be7877fdae02cb5503649af45902f`

The graph manifest reports:

- Source units: 2,217
- Represented source units: 2,147
- Explicitly excluded by evidence inventory: 1
- Outside declared source scope: 69
- Unaccounted source units: 0
- Coverage: `COMPLETE_WITH_DECLARED_EXCLUSIONS`
- Graph snapshot ID: `cfd715314b862d9c55f64a5e431dea73d6c962db69d7f44a80768cd7435fc352`

Direct inspection of the published graph manifest confirmed that `audit_engine/decision_ledger/records/README.md` is retained as a source-unit row with status `excluded_by_evidence_inventory`, reason `declared_excluded_decision_ledger_record`, and a source-content digest. No operational JSON ledger record was present in this captured records directory; the exclusion test separately exercises a record payload.

The source manifest was verified before graph projection and verified again afterward. The graph is bound to the same source snapshot ID. The run's summary reports zero unaccounted units.

## 6. Limitations and next boundary

This validates the source/graph and packaging boundary only. It does not implement Git-backed ledger reads or writes, concurrent consumption, signature verification, workflow write authority, backup/recovery, or production trust provisioning. It does not remove or alter the existing SQLite implementation.

The Git-backed ledger transaction model remains the next implementation step. It must preserve append-only event semantics, idempotency, replay protection, concurrency control, and the separation between untrusted workflow execution and privileged approval/signing.

No authoritative ledger records have been created. Repair execution remains disabled. A successful source/graph snapshot is not production authorization.
