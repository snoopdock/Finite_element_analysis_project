# AE-32C M7.5.34 — Deterministic Remediation Intake into AE-29

**Disposition:** Implemented and exact-source validated  
**Branch:** `stage1/section-uuids`  
**Validated implementation/test revision:** `0ce785571dd65a340e1959bc7b8c94e6667201c4`  
**Source/graph workflow:** [46224672039](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46224672039) — success  
**Five-backend E.8.5/E.8.8 conformance:** [46224672212](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46224672212) — success; NetworkX, SciPy, python-igraph, graph-tool and isolated SNAP jobs plus aggregate summary passed  
**Implementation scope:** Deterministic handoff and candidate-decision consumption only  
**Authority:** Candidate selection only. No repair authorization, repository mutation, commit, merge, release or production approval.

## 1. Purpose

M7.5.32 established a distinct deterministic handoff schema:

`ae29/ae32c-finding-handoff/v1`

M7.5.33 established a sealed candidate-space and replayable decision:

- `ae29/remediation-candidate-space/v1`
- `ae29/remediation-decision/v1`

The existing AE-29 `evaluate_iteration()` contract is explicitly AE-28-oriented. It validates `ae29/neural-investigation-handoff/v1` and requires a verified neural handoff before accepting a repair proposal. M7.5.34 does not weaken that contract, overload `neural_handoff_sha256`, or relabel deterministic evidence as an AE-28 interpretation.

Instead, M7.5.34 adds a separate deterministic intake contract for AE-29 to consume the M7.5.32 and M7.5.33 artifacts.

## 2. New implementation

File: `audit_engine/semantic_audit/ae29/remediation_controller.py`

Schema: `ae29/deterministic-remediation-intake/v1`

Public API, exported from `audit_engine.semantic_audit.ae29`:

- `REMEDIATION_INTAKE_SCHEMA`
- `RemediationIntakeError`
- `evaluate_deterministic_remediation_intake(...)`
- `verify_deterministic_remediation_intake(...)`

### 2.1 Required primary inputs

The intake evaluator requires all of the following:

1. original AE-32C source manifest;
2. original AE-32C graph manifest and finding ledger;
3. bounded AE-29 `RepositorySnapshot`;
4. M7.5.32 deterministic handoff;
5. AE-29 audit projection produced by that handoff;
6. sealed M7.5.33 candidate-space manifest;
7. M7.5.33 decision record;
8. declared primary decision rule and sensitivity scenarios, if used.

It replays the deterministic AE-32C bridge from its primary source/graph/snapshot inputs, revalidates the AE-29 audit projection, and replays the M7.5.33 decision from the sealed candidate space.

### 2.2 Identity and freshness checks

The intake rejects a chain unless all of these match:

- deterministic handoff digest;
- AE-32C source snapshot ID;
- AE-32C graph snapshot ID;
- finding-ledger digest;
- AE-29 bounded snapshot digest;
- AE-29 audit projection digest;
- exact target finding ID set;
- candidate-space digest and replayed decision digest.

The selected candidate must be unique in the supplied candidate space, target only findings named by the deterministic handoff, and be based on the current bounded AE-29 snapshot.

For this intake version, every action target path across the entire candidate set—not only the winner—must exist in the bounded AE-29 snapshot. Otherwise an out-of-scope alternative could distort the ranking while being impossible to inspect. This is not proof that the bounded snapshot contains every semantic dependency needed for a repair. The source/graph replay establishes consistency of the supplied sealed manifests; it does not independently query the live remote branch head.

### 2.3 Selection gates

The intake only accepts a decision with:

- `SELECTED_WITHIN_DECLARED_CANDIDATE_SET`;
- a non-null, unique selected candidate;
- an `EXHAUSTIVE` candidate-generation declaration within the declared finite domain;
- no unresolved candidate or measurement state;
- all selected-candidate hard constraints marked `SATISFIED`;
- a composition receipt marked `SATISFIED`; and
- target paths contained in the current bounded snapshot.

An incomplete, heuristic, incomparable, unknown, stale or otherwise unresolved decision cannot be promoted into a controller selection.

### 2.4 Explicit stopping boundary

M7.5.33 binds the composition receipt to the action-manifest digest and identifies its checker and checked actions, but its evaluator does not independently execute that checker. M7.5.34 preserves that distinction. The intake records:

- `composition_receipt_bound_and_reports_satisfied = true`;
- `composition_checker_independently_reexecuted = false`;
- `concrete_repair_operations_materialized = false`;
- `human_approval_record_verified = false`;
- `repair_authorized = false`;
- `repository_mutation_authorized = false`.

The controller status is therefore:

`SELECTED_AWAITING_INDEPENDENT_COMPOSITION_VALIDATION_AND_HUMAN_APPROVAL`

This is a valid candidate selection within the declared finite candidate set, not a repair-ready or repair-authorized state.

## 3. Why this does not call the existing repair lifecycle

M7.5.33 candidate actions are typed abstract actions with parameters, preconditions and expected postconditions. They are not AE-29 `write_file` / `delete_file` operations, and their action digest is not an AE-29 repair proposal digest.

The existing `make_repair_proposal()` requires concrete snapshot-bound file operations and an AE-28 `neural_handoff_sha256`. Converting abstract actions into those operations requires a separately specified, deterministic action-to-patch compiler and a distinct deterministic repair-proposal schema. Silently adapting the abstract action list or passing the deterministic handoff into the neural-handoff field would break the provenance and authority boundaries.

Accordingly, this milestone does not call `evaluate_iteration()`, `make_repair_proposal()`, `RepositorySnapshot.apply()`, `make_verification()`, `make_decision_record()` or `advance_session()`. Those remain unchanged.

## 4. Replay and tamper resistance

The intake record is content-addressed with `intake_sha256`. The verifier reconstructs the record from the original source manifest, graph manifest, snapshot, deterministic handoff, AE-29 audit projection, candidate space and decision. It compares the rebuilt record canonically and rejects digest or replay mismatch.

The intake record binds:

- deterministic handoff digest and all upstream snapshot/ledger identities;
- candidate-space digest;
- decision digest and primary decision rule;
- selected candidate ID, base snapshot, action-manifest digest, finding IDs and target paths;
- composition checker identity/version;
- every gate and the explicit authority boundary.

The verifier does not treat the intake record itself as an approval credential.

## 5. Tests and workflow

Test file: `tests/semantic_graph/test_ae29_remediation_controller.py`

The 11 tests cover:

1. deterministic handoff consumption without AE-28 relabeling;
2. replay of the complete handoff → candidate-space → decision → intake chain;
3. rejection of a handoff that cannot be rebuilt from primary source/graph inputs;
4. stale candidate-space snapshot rejection;
5. rejection of incomplete candidate generation;
6. rejection of unresolved hard-constraint selection;
7. rejection of action targets outside the bounded snapshot;
8. explicit non-claim of independent composition validation;
9. no repair, repository mutation, commit/merge or production authority;
10. intake tampering detection; and
11. public package exports.

The AE-32C source/graph workflow ran this suite after the existing bridge and quantified-decision suites at revision `0ce785571dd65a340e1959bc7b8c94e6667201c4`. The 11 intake tests passed. The full source/graph workflow succeeded at that exact revision. The five-backend E.8.5/E.8.8 workflow also succeeded at the same revision, including its aggregate conformance summary.

## 6. Deferred obligations

M7.5.34 does not establish:

- independent execution or trusted verification of the composition checker;
- semantic validity of action preconditions or postconditions;
- completeness of the bounded AE-29 snapshot for all repair dependencies;
- deterministic compilation of abstract actions into concrete file operations;
- an authenticated human approval credential or policy authorization;
- a deterministic repair-proposal schema distinct from AE-28 neural repair;
- independent verification of a materialized candidate;
- post-repair audit and a new AE-32C after-source/after-graph identity;
- atomic Git/filesystem/SQLite snapshots;
- commit, merge, release or production approval.

A staged AE-29 candidate remains distinct from a committed Git source snapshot. A new AE-32C after-state identity can be established only by a deliberate Git-tree capture after the repair lifecycle has been separately authorized and verified.

## 7. Next milestone — M7.5.35

The next stage should specify and test the missing bridge from abstract action manifests to concrete AE-29 repair operations. It must include an independently executed composition checker, a deterministic compiler with exact before/after file digests, a distinct deterministic repair schema bound to the M7.5.32 handoff and M7.5.33 decision, and a human approval contract that is verifiable rather than a caller-supplied boolean. The existing AE-28 neural handoff and repair lifecycle must remain backward-compatible.

**Production approval:** `false`.
