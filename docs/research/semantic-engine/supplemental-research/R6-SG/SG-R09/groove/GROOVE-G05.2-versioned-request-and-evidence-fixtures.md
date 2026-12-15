# G05.2 — Versioned request and detached evidence fixtures

2026-12-15 | Supplemental research on main | Stage1 read-only | MDP-HOLD-001 unchanged.

## 1. Scope and source identity
G05.1 checkpoint 22e9b7e588aeb8b26998a58275885b754855cd10. Eight input blobs downloaded in base64 form and decoded into bytes. Independently computed Git SHA1 over "blob <length>\0" + exact bytes, all eight match the pins and connector metadata. Full SHA256 and byte lengths recorded for each source. Pure JS SHA1/SHA256 checked against three known vectors each (empty, abc, multiblock). Not a cryptographic implementation certification; no original JVM archive rehash or full dependency replay. No production trust-root claim.

## 2. Wire schema and identity
Three concrete non-dispatchable request fixtures: historical and modern finite relation verification, modern CTL-03/T. Request binds exact scope manifest, full effective scope, source path/blob/full SHA256/length, operation-specific fields, route, proposed limits and authority. No expected verdict or set count in producer request. Full SHA256 over domain tag, NUL and canonical JSON; separate domains for model, request, occurrence, snapshot. Canonical encoding is a *restricted research subset*, not RFC 8785: printable ASCII strings, booleans/null, safe integers only, no negative zero/floats/exponents, object keys sorted, arrays ordered, duplicate decoded object keys refused (including escaped equivalence), forbidden prototype-related names. Strict parser bounds bytes, depth, values and string lengths; exact shape and operation matching; raw source JSON is trusted pinned input, not general hostile-source parser. Limits {"wire_bytes":2000000,"depth":24,"items":150000,"string_chars":4096,"states":2000,"occurrences":6000} apply to fixture ingestion, not existing runtime budgets. No new resource/timeout policy for production.

Snapshot contains state semantic key, Boolean truth and modern candidate counts; historical candidate counts explicitly null, not inferred from truth. Occurrence record binds version, role, source, label, binding and target. IDs are domain-separated content commitments within exact frozen model context, NOT globally unique native occurrence IDs; snapshot/model digest supplies context. Frozen exact full rows are distinct; arbitrary identical full-row parallel occurrences would require a separate stable discriminator and are rejected here. Properties and completions derived in historical mode from pinned state data; modern rows imported directly. These are reference projections, not verified new closure certificates. Evidence binds request digest and snapshot digest; attempt null, NOT_RUN, NOT_CHECKED, truth NOT_APPLICABLE and no native provenance. Verification checks structural validity, exact projection against trusted frozen source, and binding, not semantic successor completeness or CTL satisfaction.

## 3. Executed tests
| Fixture | States | Transform occurrences | Property loops | Completion loops | Transform support |
|---|---:|---:|---:|---:|---:|
| historical verify_finite_reachable_relation | 240 | 806 | 358 | 1 | 806 |
| modern verify_finite_reachable_relation | 1081 | 3816 | 1590 | 33 | 3804 |
| modern evaluate_frozen_ctl_cell | 1081 | 3816 | 1590 | 33 | 3804 |
36 targeted rejection controls, 6 positive discriminators, three exact request/evidence roundtrips. All passed. Two modern operations have distinct request digests but identical snapshot digest. Same-support forward bindings retain two distinct occurrence IDs. Recomputed digest alone does not permit modified snapshot; exact pinned-source projection still checked. Object key reorder canonicalizes identically; array order retained. Detached copies recursively frozen in V8; mutation of caller-owned nested data does not alter sealed evidence. This does not establish atomic capture from a live mutable SemanticGraph, concurrent isolation, a native certificate or an execution receipt.

## 4. Findings and remaining obligations
G05.2-L01: wire equality, byte identity, canonical request identity and mathematical equivalence remain distinct. Duplicate decoded keys and unsafe numeric forms rejected before canonicalizing; use explicit bounded type domain. Current ASCII/integer restrictions are intentionally narrow, not universal scientific data schema.
G05.2-L02: content-derived occurrence IDs distinguish bindings/roles in this frozen fixture, but do not distinguish indistinguishable duplicate full rows or establish native identity across runs. Do not silently deduplicate; require explicit discriminator for expanded scope.
G05.2-L03: digest re-sealing of corrupted data is not independent verification. Source-derived exact snapshot comparison rejects even recomputed digest; shared trusted source remains an assumption. No security/authenticated execution claim.
G05.2-L04: detached nested immutability is not atomic live capture. Existing stage1 snapshot ownership research remains open; no production API changes.

A01–A04 pass scoped fixture obligations only (A04 detached bytes and copy isolation, not producer runtime or atomic capture). A05–A12 pending. No new native runs, no execution dispatch, no mathematical closure or CTL evaluation in this gate, no stage1/production/official OI changes. V8 actual function execution; standalone Node wrapper provided but not separately executed. New limits, restricted canonicalization and identity scheme are proposed engineering choices. [Prototype](g052-request-evidence-fixtures.js), [receipt](g052-request-evidence-fixtures-receipt.json).

Disposition PASS_SCOPED_DETACHED_REQUEST_EVIDENCE_FIXTURES. Next G05.3: finite reference relation/closure vertical slice with separate checker.
