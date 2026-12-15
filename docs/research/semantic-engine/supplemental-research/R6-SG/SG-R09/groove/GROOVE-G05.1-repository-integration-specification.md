# G05.1 — Repository-specific integration specification (proposed)

2026-12-15 | Separate GROOVE supplemental research | Specification only | MDP-HOLD-001 unchanged.

## 1. Authorization and baseline

Owner continuation after G04.7 is interpreted narrowly as beginning the integration specification, not approving production integration, new runtime execution, protected admission, S00/SGFS adoption or MDP resumption. The actual hold record requires explicit MDP resumption at M1d-B16 / SG-P08. Stage1 is read-only for this supplemental track. Publish on main only. Main b7359b9db8a2a5461ccf0d75ebb1c9bb854c1e15; stage1 88bbb34508afb201f8fde833d2161620d8e5da65. The latest stage1 commit records P7.1a test-factory tranche 16 with OI-10 OPEN, authority HOLD and successor validation pending; no new test identities or protected scope changes here. This source review is not validation of that tranche.

The accompanying [draft manifest](g051-integration-specification.json) records 18 development and 3 research source pins read via connector in this stage. Large reports and orchestration file inspected selectively; no complete caller or packaging census. S12 architectural reconciliation and ADR-036 remain boundaries, not evidence that engineering is activated.

## 2. Source-specific interface reconciliation

| Source on pinned stage1 | Direct observation | Required treatment |
|---|---|---|
| graph_engine/model/semantic_graph.py | Canonical mutable dataclasses; node_id unique when add_node used, add_edge checks endpoints, parallel edges/self-loops allowed; to_dict returns nested attributes/metadata by reference | Keep existing model and wire shape. Do not equate method invariants with whole-object validity or atomic snapshot. |
| audit_engine/semantic_audit/core/semantic_graph.py | Direct re-export of canonical types | Preserve object/class identity; no wrapper/subclass replacement. |
| graph_engine/model/snapshot_integrity.py | plain_payload admits exact ordinary types/original projection; freeze_ordered detaches supported scalar/list/dict content, preserves order/types and signed zero; capture checks original fingerprint plus ordered equality; miss uses original verifier | Reuse principles and eligibility, preserve callback ownership and fallback. No claim of concurrency atomicity or cache authority. |
| audit_engine/semantic_audit/graph/analysis/identity.py | Canonical sorted JSON, order-insensitive content fingerprint, truncated SHA256 (graph 128 bits, edge 96 bits) | Preserve legacy IDs; never infer occurrence identity, isomorphism, execution provenance or type-exact ordered equality from digest. |
| graph_engine/queries/results.py | Frozen GraphQueryResult with tuple projections and mutable provenance dict | Do not overload as a full temporal or rewrite certificate. Frozen shell is not recursive immutability. |
| audit_engine/semantic_audit/graph/analysis/results.py | Versioned GraphAnalysisResult with graph/context fingerprint, observations/evidence/status and mutable dict fields | Keep existing public schema; new computational evidence can later be explicitly bridged, not silently recast as audit result. |
| audit_engine/semantic_audit/graph/service.py and analysis/engine.py | Existing analysis service facade and explicit reference/networkx/scipy/igraph/graph-tool/snap traversal routes; consumer owns legacy fingerprint verification | No GROOVE alias as a traversal backend. No changes to existing routes/parity/fallback policy. |
| specs/contracts/semantic_verification_contract.yaml and ADR-036 | Observation/evidence -> obligation -> verifier -> immutable receipt -> rule -> finding; confirmed/refuted/inconclusive/error | Preserve dependency direction; computational truth distinct from policy. No direct finding creation. |
| specs/contracts/solver_certificate_validation_contract.yaml | Producer cannot self-validate; exact encoding and certificate scope required | Apply same separation for finite relation/CTL checker, without pretending that SAT-specific formats apply. |
| pyproject.toml | Explicit graph_engine.model/contracts/queries/algorithms package includes | Do not introduce a namespace or change packaging before explicit source/caller/install review. |

## 3. Proposed representation boundary

Keep SemanticGraph as repository-owned neutral carrier. Introduce only a detached, versioned finite-transition evidence view for initial research fixtures, not a second canonical repository graph or a replacement for existing snapshot integrity. A state key identifies a state within an exact model scope; an occurrence is scoped by source, rule, binding, target and role (plus an explicit discriminator if duplicates cannot be distinguished). For the exact frozen inputs use their unique full rows and preserve every occurrence. Structural support is a separately derived projection. Property candidates, representative truth loops and synthetic completion rows remain distinct. Do not transport host-graph rewrite element IDs through a transition support tuple. Repeated equal edge records in canonical SemanticGraph have no general dedicated occurrence ID; mapping requires an explicit evidence sidecar/encoding contract, not invented identity on existing objects. A later real repository encoding must establish correspondence of the declared operation and certificates; not in this slice.

Identity lanes: source bytes and pinned Git blob, legacy semantic graph content, detached ordered witness, state key, graph-local element, occurrence, support, request digest, attempt identity, certificate digest. None silently substitutes for another. Use versioned, strict admitted serialization for new requests; bind complete exact bytes and semantics with domain-separated full SHA256 in later gate; reject ambiguous types/duplicate keys and retain original source bytes. Do not change legacy hashes. A digest is not a proof of semantic correctness/authenticated execution. No new digest is computed or trusted in this specification.

## 4. Operation and result contracts (draft)

Only two operations in the first vertical slices: verify finite reachable relation; evaluate exact frozen CTL cell. Frozen original grammar, separate historical/modern scope. Closure request must bind initial state, carrier/occurrence rows, valuation and completion policies, source-derived successor semantics and required complete/partial evidence. CTL adds exact formula text/AST, atom meanings, relation profile, initial state and explicit fairness policy. The manifest contains a non-dispatchable concrete draft for modern CTL-03/T: AF hasLeader, reference only, initial false, 544 satisfying states as inherited expected evidence, not supplied to the producer as a search stopping condition. Expected answer is in the specification's fixture oracle, not the operation request. Request digest and execution resource policy deliberately unresolved. No use of native backend labels as dispatch endpoints. For now the historical/modern frozen references are the inputs; no novel host graphs or native JVM.

Use independent axes for request admission, execution status, mathematical truth, certificate disposition and native provenance. An execution COMPLETE is not proof; a timeout may preserve a verified partial witness but cannot authorize a global negative inference. A complete finite relation requires verified reachability and exact successor coverage, not just endpoint closure. CTL needs exact independently computed set and initial membership; an invalid native claim cannot be turned into native success by reference fallback. Bind results to complete request and run identity, producer and independent checker versions, immutable evidence digests and scope. No audit finding, policy promotion or publication side effects; bridge only after separate authorization. Proposed labels are not replacements for existing verification decisions.

## 5. Bounded gates and acceptance

| Gate | Objective |
|---|---|
| G05.1 | Source-grounded integration specification (this document) |
| G05.2 | Draft strict request/evidence schema, detached fixture identity and adversarial serialization controls |
| G05.3 | Finite reference relation and closure vertical slice with separate checker |
| G05.4 | Frozen CTL-03/T operation, exact satisfaction set and independent comparison |
| G05.5 | Failure, resource, cancellation, stale evidence, repeatability and isolation |
| G05.6 | Integration qualification and separately authorized adoption review |

All subsequent gates pending; not authority to execute or modify stage1. Research fixtures should remain outside production imports until separately authorized; decide concrete package paths only after source/caller/installation reconciliation. No branch creation, workflow/profile/budget/timeout changes. Acceptance conditions in accompanying manifest are planned, not tested. Key discriminators: complete state discovery with 3 missing occurrences; equal-content occurrence erasure/recreation; same-cardinality wrong CTL set; stale request; malformed/unsupported evidence; copied reference output posing as native. Preserve 240/806 historical and 1081/3816 modern reference denominators, 3804 modern support rows, 1590 property loops, 33 transformer deadlocks; verify exact identities, not counts. Maintain existing OI-10 R1–R13 and open P7 ownership/capture obligations, not a new bypass or waiver.

## 6. Findings and limitations

G05.1-L01: canonical model edge record has no dedicated occurrence identity and mutable graph/payload aliases exist by design. A transition-system view needs explicit identity/ownership without altering or misrepresenting the existing model; no active defect or bypass demonstrated.
G05.1-L02: legacy fingerprint and exact ordered snapshot witness represent different equivalence obligations, and the witness depends on consumer-owned live bindings and stable synchronous content. Do not use it as an atomic snapshot or generalized admission gate.
G05.1-L03: GraphQueryResult and GraphAnalysisResult frozen dataclasses do not recursively freeze nested dictionaries. A separate evidence envelope and independently checked receipt is necessary for the new operation; no production API change.
G05.1-L04: existing selector is a traversal mechanism; adding GROOVE as a traversal backend would conflate distinct mathematical operations. A separate operation-specific boundary is required. No claim other libraries lack relevant functionality.
Source inspection only, no new code, experiments, installed/native validation or full transitive byte replay. One guessed identity path returned 404; actual audit-owned identity module located and read. Source pins are connector-reported. Preserve prior source/ownership/semantic limitations, no official OI changes. G05 numbering, draft wire shape and gate boundaries are proposed engineering decisions.

Disposition: SPECIFICATION_RECORDED_NOT_IMPLEMENTED. Next G05.2 proposed, still non-production research. Production readiness NOT_READY; MDP-HOLD-001 and stage1 authority HOLD unchanged.
