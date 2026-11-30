# M7.5.45 — AE-32C investigator consumption of verified graph-snapshot provenance

**Branch:** `stage1/section-uuids`  
**Status:** implementation and 6-test consumer suite passed exact-source CI  
**Prerequisites:** M7.5.42v independent projection verifier; M7.5.43 v2 child snapshot; M7.5.44 opt-in AE-32B installation

## 1. Purpose

M7.5.44 makes the verified v2 graph available to AE-32B query tools. The next consumer is `RepositoryInvestigator` in `audit_engine/semantic_audit/ae32c/investigator.py`, which records evidence-tool provenance, checks snapshot stability, and constructs model-facing evidence views and final reports.

The investigator must carry the v2 graph lineage through the investigation. It must not treat a graph fingerprint alone as the complete identity of a projected child snapshot.

## 2. Required lineage fields

For a v2-installed evidence tool, capture and preserve:

- `graph_snapshot_v2_id`;
- `parent_graph_snapshot_id`;
- `projection_verification_id`;
- v2 manifest digest;
- existing source manifest digest, graph fingerprint and graph projection version.

All tool responses within one investigation must agree on the v2 lineage. A mismatch is a fail-closed provenance error. A v1/default evidence tool must not unexpectedly introduce v2 lineage fields.

## 3. Snapshot stability

At investigator construction, capture the v2 snapshot ID, parent snapshot ID, v2 manifest digest and projection verification ID from the installed AE-32B evidence tools.

During snapshot verification, require those values to remain unchanged, in addition to the existing source manifest and graph fingerprint checks. The investigator does not rebuild or reinterpret the v2 manifest; cryptographic/semantic v2 verification remains the responsibility of the M7.5.43 verifier.

## 4. Model and report visibility

- Graph-neighbor model views include v2 snapshot, parent and verifier IDs when present.
- The complete evidence ledger retains the full provenance mapping.
- Final JSON and Markdown investigation reports expose the v2 lineage when present.
- The v1/default path does not emit empty v2 fields or extra v2 Markdown lines.
- Source-only control mode continues to withhold graph-derived metadata, including the new v2 lineage fields.

## 5. Tests

The dedicated consumer tests cover:

- stable v2 lineage accepted across evidence responses;
- altered projection-verification ID rejected;
- unexpected v2 lineage rejected for a v1 investigation;
- Markdown report exposes v2 IDs when present;
- default Markdown report omits empty v2 lineage.

The M7.5 workflow runs this module after installing the declared AE-32B YAML parser dependency. The exact-source run [46356093361](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46356093361) passed all 6 consumer tests on commit `a098ca88fff4fd70dfdf732ed62ff246794692a0`; see `AE-32C-M7.5.45-Validation-Record-46356093361.md`.

## 6. Scope boundary

This increment does not construct graphs, install projections, rebuild snapshots, or change graph queries. It consumes provenance already verified and installed by M7.5.44.

It does not authorize default activation, v1 mutation, persistence, publication, repair, semantic acceptance, or scientific-content validation.
