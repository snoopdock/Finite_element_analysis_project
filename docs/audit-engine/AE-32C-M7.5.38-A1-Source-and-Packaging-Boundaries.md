# AE-32C M7.5.38-A1 — Source and Packaging Boundaries

**Status:** Implementation committed; GitHub Actions validation pending  
**Branch:** `stage1/section-uuids`  
**Implementation commit:** `481c02b399e0d13e9998af845f4fd0ffc3b3b892`  
**Follow-up test commit:** pending  
**Repair execution:** Disabled

## 1. Repository inspection findings

The AE-32C source snapshot manifest is a full Git-tree inventory. It records every tracked tree entry and content digest; it does not itself decide which files become semantic source units.

The graph projection uses AE-32B `RepositoryEvidenceTools`, which in turn uses AE-32A `audit_repository`. Before this change, the scanner selected text files by suffix and its generic runtime/generated exclusions. There was no explicit rule for the new operational ledger-record directory.

The graph coverage builder already distinguishes files that are represented, excluded by evidence inventory, outside declared source scope, and unaccounted. Therefore the ledger data can remain in the full Git source inventory while being excluded from semantic ingestion.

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

A packaging test builds both wheel and source distribution, then checks that the schema is present and that no operational records path is present.

## 4. Tests added or extended

- `test_m7_5_38_source_boundary.py`: verifies that implementation and schemas remain indexed while approval record JSON and record README content are excluded.
- `test_m7512_source_inventory.py`: verifies mandatory exclusion and complete source-unit accounting.
- `test_ae32c_graph_snapshot.py`: verifies that excluded ledger records remain accounted for and do not create unaccounted units.
- `test_m7_5_38_packaging_boundary.py`: verifies schema inclusion and operational-record exclusion in both built distribution formats.

The source/graph workflow runs these tests before source snapshot capture.

## 5. Limitations and validation status

The implementation is committed, but this record does not claim the GitHub Actions run passed. The workflow must execute on the branch and its logs must be inspected.

The source snapshot manifest still records the ledger files and their digests. This change only excludes the records directory from semantic source ingestion and extractor candidacy.

This change does not implement Git-backed ledger reads or writes, concurrent consumption, signature verification, workflow write authority, backup/recovery, or production trust provisioning. It does not remove or alter the existing SQLite implementation.

No authoritative ledger records have been created. Repair execution remains disabled.
