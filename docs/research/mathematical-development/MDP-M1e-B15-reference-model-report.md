# MDP-M1e-B15 — Representation-preserving mutation, delta composition and evidence-admission countermodels

Date: 2026-12-19
Status: synthetic reference-model verification PASS; repository/backend conformance NOT TESTED.

## Formal scope

The carrier is a finite typed, attributed directed multigraph with persistent vertex and edge identities. The executable fixture fixes two possible vertex IDs (`a`, `b`), two possible edge IDs (`x`, `y`), a single vertex type and edge type, two possible vertex attribute values (`0`, `1`), and a single edge attribute value. Vertices may be absent. Edges may be absent or have any endpoints among present vertices, including self-loops and parallel edges. Graphs are labeled; no quotient by isomorphism is taken.

Number of graphs: 1 (no vertices) + 2 * 2 * 2^2 (one vertex) + 2^2 * (1+2^2)^2 (two vertices) = 117.

For snapshots A and B, delta(A,B) records additions, deletions, and changed records by stable identity. Applying a delta checks that its source graph matches the actual base and reconstructs B. Count balance checks are included. A separate encoding/decoding check uses JSON serialization. This test does not model renames or cross-snapshot identity correspondence when IDs are unstable.

## Reported local execution

| Test | Count | Result |
|---|---:|---|
| Encoding/decoding round trips | 117 | PASS |
| Ordered graph-pair delta reconstructions | 13,689 | PASS |
| Ordered triple endpoint compositions over 9 selected graphs | 729 | PASS |
| Simplified admission truth-table cases | 64 | PASS |
| Negative and positive counterexample checks | 10 | PASS |

These counts are from a locally generated synthetic reference-model execution, **not an independent oracle or repository CI run**. See companion JSON. The local script is not part of this research-document commit.

## Evidence interpretation

These are synthetic reference-model results, not tests of installed graph libraries, actual adapter cache coherence, RPC execution, independent native read-back, GitHub workflow provenance, or live SNAP worker behavior. Admission cases use Boolean predicates and should not be interpreted as authentication or attestation. The `ACCEPT` label denotes only the result of that simplified predicate.

## Remaining proof and implementation obligations

1. Test actual repository adapters and native worker execution, with independently sourced read-back.
2. Test the composition of normalized delta records and event journals, not just endpoint equality.
3. Add a genuine shared-term graph model with object and occurrence identities; the current two-edge-to-one-target witness establishes common-target references but does not model term unfolding.
4. Add explicit negative evidence for conflicting read-backs, wrong hashes, invalid schema, and mismatched snapshot identity; these should produce REJECT when a contract violation is demonstrated, versus HOLD for insufficient evidence.
5. Exhaust all graph triples if required (117^3 = 1,601,613), or use an algebraic proof of composition plus independent property-based tests.
6. Add independent oracle and mutation testing to avoid testing an implementation solely against itself.
7. Verify journal preservation, deletion/reinsertion semantics, cache invalidation, stale publication and concurrency behavior.
8. Reconcile the candidate register and only then update the cumulative 434/660 baseline.

## Proposed next milestone

M1e-B16 — Independent-oracle validation, journal-sensitive composition, and native backend admission witnesses.

No canonical MF status, OI status, implementation code, or backend conformance is changed by this research record.
