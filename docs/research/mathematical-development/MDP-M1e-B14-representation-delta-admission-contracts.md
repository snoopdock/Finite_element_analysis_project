# MDP-M1e-B14 — Representation contracts, exact delta accounting and observation/admission boundaries

Status: PROVISIONAL RESEARCH SPECIFICATION. No mathematical qualification, canonical MF admission, implementation conformance or OI disposition is claimed.

## Proposed contract families

1. **Operation-relative representation.** Sufficiency of a graph representation is relative to an operation and its preservation requirements; no general backend equivalence follows from a capability label.
2. **Exact endpoint delta.** Given fixed identity, schema and snapshot semantics, an exact delta must reconstruct the target graph from the source graph. Net counts alone are insufficient.
3. **Endpoint versus event history.** A net-zero endpoint delta can coexist with nonempty mutation history. Event-journal reconstruction is a separate obligation.
4. **Observation versus admission.** Execution, response, integrity verification and authoritative admission are distinct evidence states; explicit gates are required for promotion.
5. **Relative completeness.** Coverage is meaningful only relative to a declared required universe and checked correspondence between required and exercised cases.

## Countermodel directions

Test identity collision, parallel edges, self-loops, deletion/reinsertion, shared structure, net-zero event histories, stale snapshots, unsupported capabilities, simulated RPC observations and incomplete manifests. Each witness must check admissibility of its premises before claiming refutation.

## Research disposition

These are proposed definitions and verification obligations, not independently reviewed theorems. Counts or grouping claims from exploratory discussion are not treated as canonical register entries. B15 supplies a bounded synthetic reference model, not native backend conformance. Do not modify the existing MF register, qualification status, engineering code or OI logs on the basis of this note.
