# MDP-M1b-B04 — Graph operation contracts, effective selectors and native correspondence

2026-12-13 | M1b IN_PROGRESS. Owner authorized continuation. Ten additional records within established ten-source batch cap. Frozen stage1 9bd319c3a9942327378735d5f1177d678539ba70; live engineering head at entry 59d2cb29f0bed1f3e071cf6f33e10b5aae96e90c; main entry 9ff490c3f8c8c984164ed43da9748896cf6a370f. No silent manifest rebase. No deletion, status promotion, canonical allocation, engineering/OI/SGFS/S12/QF/S00 changes.

## 1. Method and evidence boundary

Retrieved exact frozen documents, nine read for relevant content in full and E8.8.1 selected lines 1–109; lines110–164 retained deferred, not read. No new external literature research, source code reading, mathematical proof execution, native run or CI/artifact retrieval. Source-specific mathematical claims and own formalizations distinguished. Reopened MF statement/assumption/limit fields for 0009,0014–0016,0021,0025,0028,0038,0042,0044,0055,0060,0062,0069,0092,0094,0135,0141,0168; 169 headings and pending markers counted. Reopened all three prior local ledgers (71 groups). Crosswalk is RELATED_TO only; some reviewed MF bodies not used. No complete source extraction or final semantic deduplication.

- **CAP / M1A-E-0586** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/decisions/ADR-012-semantic-graph-backend-capability-registry.md), blob c11038c6f294a1209feec6c537cdcaa85d55ac86, examined 1–47 of 47 line-split positions.
- **RES / M1A-E-0591** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/decisions/ADR-017-backend-execution-result-contract.md), blob 7ad28f183acde91d6af7f50a5d88a9ab5011696b, examined 1–78 of 78 line-split positions.
- **NAT / M1A-E-0624** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/decisions/ADR-045-unified-native-graph-adapter-traversal.md), blob 398f8d8d7650647fb282e429800d433ab8c1a9fe, examined 1–26 of 26 line-split positions.
- **CONF / M1A-E-0630** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/decisions/ADR-048-native-graph-backend-conformance.md), blob 02ff1ceac5a69c6c1c8d852097132510b65055a7, examined 1–36 of 36 line-split positions.
- **E85 / M1A-E-0174** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-32C-E8.5-Native-Graph-Backend-Conformance.md), blob 77502fae501b29c8a6d478088721f4a0ab793e13, examined 1–130 of 130 line-split positions.
- **E881 / M1A-E-0178** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-32C-E8.8.1-NetworkX-Native-Adjacency-and-Repository-Conformance.md), blob 1e9937229f4f4a03248989d3a53d3605a5bbf03a, examined 1–109 of 164 line-split positions.
- **INT / M1A-E-0423** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-S1.20-F2d.3-Effective-Intent-and-Reader-Contracts.md), blob 61f0e57f25bba589cee901a5cef272551411422b, examined 1–69 of 69 line-split positions.
- **WIT / M1A-E-0431** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-S1.20-F2f.2-Neutral-Witness-and-Consumer-Projection-Specification.md), blob 06501058c36e6bdf2e25c35c07b638f446cd5f2f, examined 1–89 of 89 line-split positions.
- **OP / M1A-E-0442** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-S1.20-F2h.2-Minimal-Computational-Operation-Contract.md), blob 36633526d42f94b998af308b84173ddc2d75f904, examined 1–37 of 37 line-split positions.
- **ADM / M1A-E-0444** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-S1.20-F2i.1-Shared-Traversal-Admission-Characterization.md), blob 46f55ce84d1aa0a9b9d521a042d69e03d25116b2, examined 1–67 of 67 line-split positions.

## 2. Preliminary intake

22 groups, all PENDING, including definitions, propositions, counterexamples and deferred profiles. Own formalizations are candidates, not independently qualified theorems or adopted interfaces.

### MDP-G-B04-01 — Capability declaration versus operational capability

**Source:** CAP lines 29–46; CONF lines 9–21; E85 lines 7–17,44–54. **Type:** Definition / correspondence problem. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** DEFINITION_REVIEW.

**Statement / formalization:** Define declared capability relation C_dec(b,p,o), where b includes backend/version/environment, p is admitted profile and o operation. Actual capability C_act requires a suitable realization with independently checked correspondence on that profile. Registration, importability, projection, query parity and runtime acceptance are distinct predicates.

**Limits:** No implication from registry presence to execution or correctness. Source profiles historical; no current installed-library assessment or ranking. Potential future capability ontology.

**Provisional RELATED_TO:** MF-A-0060, MF-A-0062, MF-A-0014. Earlier intake: MDP-G-B02-06. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-02 — Common result envelope with backend-specific payload

**Source:** RES lines 16–29,50–77; CAP lines 29–46. **Type:** Definition / representation contract. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** SPECIALIZATION_REVIEW.

**Statement / formalization:** Source result envelope contains native artifact, backend identity/metadata, provenance, transformations and loss report. Own formalization as tagged sum of backend result domains with shared typed observations, not a claim all native payloads are identical or can be losslessly decoded.

**Limits:** Distinguish envelope grammar from mathematical interpretation, correspondence and authentication. Preserve RDF and sparse numerical result alternatives.

**Provisional RELATED_TO:** MF-A-0009, MF-A-0060, MF-A-0062. Earlier intake: MDP-G-B02-06, MDP-G-B02-07, MDP-G-B02-18. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-03 — Exact native read-back on a declared graph profile

**Source:** NAT lines 12–22; E85 lines 21–42. **Type:** Proposition / correspondence hypothesis. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** REUSE_SCOPE_EXTENSION.

**Statement / formalization:** Let e_b encode canonical graph G and d_b decode actual native representation with necessary side data. Exact read-back requires d_b(e_b(G))=G under stated typed equality, including isolated nodes and edge occurrence payload/multiplicity. This does not establish operation commutation.

**Limits:** Own mathematical formulation of source gate. Raw uniqueness, ordered occurrence inventory and runtime binding separate; equality of digests insufficient. No universal backend claim.

**Provisional RELATED_TO:** MF-A-0015, MF-A-0016, MF-A-0062, MF-A-0009. Earlier intake: MDP-G-B02-01, MDP-G-B02-06, MDP-G-B02-15. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-04 — Hybrid CSR plus semantic side channel

**Source:** NAT lines 16; CONF lines 33–35; E85 lines 44–54. **Type:** Formalization / deferred representation profile. **Disposition:** PENDING; DEFERRED_WITH_REASON. **Route:** DEFERRED_WITH_REASON.

**Statement / formalization:** Represent a finite labelled multigraph by a pair (M,S) with M native sparse adjacency and S exact occurrence/metadata side data. Require explicit decoder and consistency between M's supported adjacency semantics and S; matrix alone need not determine labelled parallel occurrences.

**Limits:** No claim particular SciPy aggregation, zero/weight convention or storage ordering established from these sources. No proof all sparse encodings lossy. Defer exact numerical profile and native support theorem until selected.

**Provisional RELATED_TO:** MF-A-0009, MF-A-0016, MF-A-0021, MF-A-0060, MF-A-0062. Earlier intake: MDP-G-B01-02, MDP-G-B02-07. Not proven duplicate or prerequisite.

**Reactivation:** When selected mathematical prerequisite, justified source screening or application requires this profile; retain exact source and reason.

### MDP-G-B04-05 — Operation-relative backend commutation

**Source:** CONF lines 13–27; E85 lines 32–42,114–125; NAT lines 14–22. **Type:** Proposition / equivalence formalization. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** REUSE_SCOPE_EXTENSION.

**Statement / formalization:** For admitted (G,q), define reference observation O(G,q) and decoded backend result h_b(F_b(e_b(G),q_b)). Exact operation equivalence on profile requires equal observations for every admitted input, including refusal/definedness, ordered evidence and bounds when contract includes them.

**Limits:** Own formula; e_b read-back alone insufficient. Finite parity tests are evidence only on tested inputs, not proof for every graph. Distinguish observation families and protected legacy output; independent result checker needed.

**Provisional RELATED_TO:** MF-A-0009, MF-A-0055, MF-A-0060, MF-A-0062. Earlier intake: MDP-G-B01-15, MDP-G-B02-06. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-06 — Finite conformance versus universally quantified correctness

**Source:** E85 lines 9–17,32–42,100–125; CONF lines 9–19,25–35. **Type:** Formalization / negative evidence boundary. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** RELATED_CORRESPONDENCE.

**Statement / formalization:** Source fixture contains five nodes, eight occurrences, parallel edges, loop, cycle and isolate; seven traversal cases repeated twice. Agreement on tested (G,q) pairs cannot establish universal agreement on unrestricted inputs without a general proof or checked exhaustive finite domain. Deterministic repeat is distinct from independent oracle.

**Limits:** Own formal distinction, historical 14/14 per supported local backend not new run. Mock API, real projection and actual runtime compatibility separate. Preserve optional skips and source-specific SNAP hold; no current status claim.

**Provisional RELATED_TO:** MF-A-0025, MF-A-0042, MF-A-0060, MF-A-0092. Earlier intake: MDP-G-B01-15, MDP-G-B02-22, MDP-G-B03-18. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-07 — Hybrid native adjacency versus native whole algorithm

**Source:** E881 lines 31–51; NAT lines 14–22. **Type:** Definition / refinement obligation. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** RELATED_CORRESPONDENCE.

**Statement / formalization:** Source uses NetworkX succ/pred to retrieve occurrence adjacency while AE-32 implements BFS ordering, limits and evidence. Define separate primitive adjacency correspondence and traversal-control correctness; observing native adjacency is not observing native bfs_edges invocation.

**Limits:** Exact occurrence mapping, native lookup and actual executed algorithm must be separately observed; local lookup may coexist with full projection audit/reference work. No new proof or performance claim.

**Provisional RELATED_TO:** MF-A-0060, MF-A-0092, MF-A-0014. Earlier intake: MDP-G-B01-05, MDP-G-B01-15, MDP-G-B01-16. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-08 — Counters measure different work populations

**Source:** E881 lines 44–51,59–69; OP lines 15–18; ADM lines 9,25–29. **Type:** Definition / cost-model question. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** SPECIALIZATION_REVIEW.

**Statement / formalization:** Separate attempts, admitted operations, adjacency retrievals, occurrences read, examined traversal events, visited nodes, projection audits, parity calls and publication. A visited/step bound in abstract traversal does not bound preprocessing, comparison, I/O or resource consumption of whole execution.

**Limits:** Source exact unit definitions must be pinned for a chosen counter profile; no universal conservation identity across scopes. Preserve finite-step and integrity lower-bound routes.

**Provisional RELATED_TO:** MF-A-0025, MF-A-0092, MF-A-0135. Earlier intake: MDP-G-B01-16, MDP-G-B01-19, MDP-G-B01-20. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-09 — ALL, SET(empty), omission and null are distinct at admission

**Source:** INT lines 9,17–24,62–63; OP lines 12–13,36. **Type:** Definition / scope distinction. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** REUSE_SCOPE_EXTENSION.

**Statement / formalization:** Candidate tagged selector L=ALL or SET(T), T a finite label set. Eligibility for edge label l is true for ALL and l∈T for SET(T); empty SET admits none. Omission resolves a versioned default, null treatment depends on admitted public profile.

**Limits:** Do not import prospective strict rejection of null into legacy behavior. In fixed finite label universe ALL and SET(all labels) may share eligibility but remain distinct intent; B01 traversal selector reused provisionally.

**Provisional RELATED_TO:** MF-A-0009, MF-A-0060, MF-A-0055. Earlier intake: MDP-G-B01-11. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-10 — Relation-list quotient preserves eligibility, not submitted order

**Source:** INT lines 19,24,46,64; OP lines 13,24,36. **Type:** Proposition / equivalence formalization. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** SPECIALIZATION_REVIEW.

**Statement / formalization:** For finite sequences of stable labels define q(L)=set(L). Membership test factors through q, hence permutations/repetitions preserve that predicate. Ordered submission, exact wire identity, observed call arguments and other operations may differ.

**Limits:** Own elementary formulation, not universal execution equality. Stateful string conversion, ordered choice, duplicate observations and unsupported inputs excluded. Relate to MF-A-0009/0060 without duplicate allocation.

**Provisional RELATED_TO:** MF-A-0009, MF-A-0060, MF-A-0062. Earlier intake: MDP-G-B01-11, MDP-G-B01-17, MDP-G-B02-15. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-11 — Legacy collapsed selector cannot determine successor replay

**Source:** INT lines 7–9,48–58,62–64; OP lines 36. **Type:** Counterexample / nonrecoverability candidate. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** SPECIALIZATION_REVIEW.

**Statement / formalization:** Two legacy STRUCTURAL requests with same ID/source on edgeless graph (omitted/default-all vs explicit empty) produce identical predecessor records in source account. On successor with one eligible outgoing edge their discoveries differ. If projection P identifies two inputs while target replay R differs, no deterministic R=d∘P can realize both.

**Limits:** Source counterexample conditional on actual legacy projection/fixture; no digest collision required. Preserve original bytes and unknown intent rather than invent defaults. Also retain unbounded-depth-to-default loss.

**Provisional RELATED_TO:** MF-A-0009, MF-A-0060, MF-A-0062. Earlier intake: MDP-G-B02-05, MDP-G-B02-18, MDP-G-B03-22. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-12 — Submitted request, effective plan, execution and publication

**Source:** INT lines 11–24,28–37,50–58; OP lines 11–14. **Type:** Formalization / identity lanes. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** RELATED_CORRESPONDENCE.

**Statement / formalization:** Define typed maps from admitted submitted request and versioned consumer profile to effective plan; execution binds snapshot/context, actual calls, executor/version and occurrence; publication binds execution/outcome/coverage. Many submissions may share plan. Same plan on changed graph is a different occurrence.

**Limits:** Source prospective identities not adopted; canonical preimage equality separate from digest equality and raw byte provenance. Do not recover wire spellings lost before normalization. Strict portable domain not retroactive public restriction.

**Provisional RELATED_TO:** MF-A-0009, MF-A-0060, MF-A-0062, MF-A-0135. Earlier intake: MDP-G-B02-17, MDP-G-B02-18, MDP-G-B02-23. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-13 — Adaptive composite operation versus static plan

**Source:** INT lines 48–58; OP lines 14,17,28. **Type:** Formalization / deferred profile. **Disposition:** PENDING; DEFERRED_WITH_REASON. **Route:** DEFERRED_WITH_REASON.

**Statement / formalization:** Source IMPACT consumer selects ownership-derived seeds and budget allocation before/after observed results; record actual child calls with parent occurrence, ordinal and phase. A static list of initial arguments cannot in general represent adaptive control decisions without transition policy and observations.

**Limits:** Not impossibility of all static encodings of adaptive programs. Need exact policy, branching, bounds and receipt semantics. No generalized IMPACT or scientific planner selected; preserve as deferred profile.

**Provisional RELATED_TO:** MF-A-0060, MF-A-0092, MF-A-0135. Earlier intake: MDP-G-B03-06, MDP-G-B03-07. Not proven duplicate or prerequisite.

**Reactivation:** When selected mathematical prerequisite, justified source screening or application requires this profile; retain exact source and reason.

### MDP-G-B04-14 — Snapshot-local occurrence references and examination events

**Source:** WIT lines 43–49,61–72. **Type:** Definition / occurrence-event distinction. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** SPECIALIZATION_REVIEW.

**Statement / formalization:** Source witness keys an occurrence by snapshot and index, event by per-walk ordinal. Same occurrence may be examined in multiple expansions; equal rows at different indices remain distinct. Own formal model has occurrence map e:E_v→row and event map a:J→E_v with noninjective a allowed; event includes orientation, depth, disposition.

**Limits:** Snapshot-local index not durable cross-snapshot identity; event membership and ordering require exact inventory. Do not deduplicate events by content ID. No mathematical claim of all native iteration conventions.

**Provisional RELATED_TO:** MF-A-0016, MF-A-0021, MF-A-0062, MF-A-0168. Earlier intake: MDP-G-B01-11, MDP-G-B01-17, MDP-G-B02-03. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-15 — No universal left inverse for lossy witness projection

**Source:** WIT lines 30–36,61–72. **Type:** Proposition / noninjectivity candidate. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** REUSE_SCOPE_EXTENSION.

**Statement / formalization:** For declared full witness domain W and legacy projection P, if distinct witnesses w1≠w2 have P(w1)=P(w2), no function D satisfies D∘P=id_W. Source observes omission of exact duplicate occurrence and examination events, orientation representative loss and parameter collapse.

**Limits:** General set-theoretic candidate already related to factorization; actual counterexample profiles and exact equality need qualification. Do not conflate content-level selection, byte binding and exact history. Fresh computation is new execution.

**Provisional RELATED_TO:** MF-A-0009, MF-A-0062, MF-A-0060. Earlier intake: MDP-G-B01-15, MDP-G-B01-17, MDP-G-B02-03. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-16 — Termination reason and target decision are orthogonal

**Source:** WIT lines 49–57; INT lines 37; OP lines 15–16. **Type:** Definition / outcome contract. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** REUSE_SCOPE_EXTENSION.

**Statement / formalization:** Separate exhausted within declared depth/filter, step limit, visited limit and refusal from FOUND/NOT_FOUND/UNKNOWN. Own scope criterion: valid positive path may establish existence despite truncation; no-match only for exact admitted scope with checked complete search/negative certificate.

**Limits:** Root=target semantics profile-specific; no implicit reflexivity. Exhaustion within finite depth not global absence. Witness validity not alone shortestness. Reuse earlier A/B/C and completeness candidates.

**Provisional RELATED_TO:** MF-A-0025, MF-A-0028, MF-A-0042, MF-A-0044, MF-A-0141. Earlier intake: MDP-G-B01-13, MDP-G-B01-14, MDP-G-B03-19. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-17 — Registry binding and verification state do not establish computation

**Source:** WIT lines 32–35,53–57,69–74,78–86. **Type:** Formalization / evidence semantics. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** RELATED_CORRESPONDENCE.

**Statement / formalization:** Source scoped controls: original registry refuses altered bytes; newly generated registry can accept its declared bytes without checking possible traversal orientation; both CONFIRMED and REFUTED can have VALIDATED evidence. Define separate predicates for byte binding, admissible graph-relative witness, actual operation, proposition decision and maturity.

**Limits:** Historical finite findings, not arbitrary bypass or production flaw assertion. Independent expected obligation and actual observed trace separate. Source grounding, context recognition and authority needed.

**Provisional RELATED_TO:** MF-A-0014, MF-A-0038, MF-A-0060, MF-A-0135. Earlier intake: MDP-G-B01-15, MDP-G-B02-19, MDP-G-B02-22, MDP-G-B03-20. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-18 — One-shot selector reuse can invalidate parity comparison

**Source:** ADM lines 27–29,35–37,45–56; OP lines 11–12. **Type:** Counterexample / stateful input formalization. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** POTENTIALLY_DISTINCT_COUNTEREXAMPLE.

**Statement / formalization:** Source reports actual NetworkX/SciPy one-shot selector parity failure but reiterable selector success. Own model: consuming iterator i yields label sequence L and state exhausted; second consumption gives empty. Two operations nominally called with same object need not receive equal effective arguments.

**Limits:** Distinguish iterator state from stable mathematical set, reference parity input correspondence from native algorithm defect. Do not disable parity or claim normalization-before-adjacency is compatible. Preserve measured diagnostic no-parity controls only.

**Provisional RELATED_TO:** MF-A-0009, MF-A-0055, MF-A-0060, MF-A-0092. Earlier intake: MDP-G-B01-11, MDP-G-B01-15, MDP-G-B01-18. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-19 — Admission order, effects and competing faults

**Source:** ADM lines 27–37,45; OP lines 16,36. **Type:** Formalization / partial operation equivalence. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** POTENTIALLY_DISTINCT_REFINEMENT.

**Statement / formalization:** Source admission order direction→membership→depth→visited→step→adjacency→selector→walk→evidence; native attempt wraps this. Model ordered partial transitions and observable failures; moving a validation can change first error or whether prior effects occur. Bool, fractional/nonfinite depth and stringification show annotations not runtime domain proof.

**Limits:** Do not make strict typed proposed domain replacement without compatibility decision. Stateful label conversion can differ per call; require exact error/effect semantics. No fresh experiment or production fix.

**Provisional RELATED_TO:** MF-A-0055, MF-A-0060, MF-A-0092, MF-A-0135. Earlier intake: MDP-G-B01-18. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-20 — Mutable fixture aliases can invalidate repeated experiment assumptions

**Source:** ADM lines 31–33,41–45,60–66; WIT lines 55. **Type:** Counterexample / state isolation obligation. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** SPECIALIZATION_REVIEW.

**Statement / formalization:** Source reports published(index) returned global fixture by reference and mutation changed later inputs; deepcopy correction restored pristine fixture and repeated positive bundle. Own abstract counterexample: read two references to same mutable record, modify through one, other no longer denotes original value.

**Limits:** Separate mathematical reproducibility under fixed inputs from execution isolation and test-harness correction. No claim historical process tracing or all deep copies safe for arbitrary objects; preserve original and corrected evidence.

**Provisional RELATED_TO:** MF-A-0060, MF-A-0062, MF-A-0092. Earlier intake: MDP-G-B01-19, MDP-G-B02-12, MDP-G-B02-13. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-21 — Graph-surfaced source path is not a verified source read

**Source:** E881 lines 53–107; WIT lines 32–33; OP lines 15–18. **Type:** Correspondence / source-grounding contract. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** RELATED_CORRESPONDENCE.

**Statement / formalization:** Source chain index→canonical graph→native projection→bounded query→path/hash metadata→validated source read→evidence. Need independent mapping of path/snapshot/bytes and read scope. Native graph operation cannot infer actual code execution or access authority. Historical trace_execution_context/find_workflow_context remained separate routes.

**Limits:** Source E8.8.1 historical integration gap not current status; no repository-backed test replay. Distinguish orchestrator prefetch vs model request, source evidence vs graph result. No LLM/backend authority.

**Provisional RELATED_TO:** MF-A-0014, MF-A-0038, MF-A-0062, MF-A-0135. Earlier intake: MDP-G-B01-15, MDP-G-B02-08, MDP-G-B03-18. Not proven duplicate or prerequisite.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B04-22 — Native compatibility, alternative environments and capability-specific proof

**Source:** E85 lines 54–85,108–125; CONF lines 18–21,30–35; E881 lines 12–13,93–107. **Type:** Formalization / deferred research. **Disposition:** PENDING; DEFERRED_WITH_REASON. **Route:** DEFERRED_WITH_REASON.

**Statement / formalization:** Preserve native library/version/environment, optional install failure, fake-module tests, separate RDF subsystem and detached runtime compatibility as future capability profiles. Adapter presence, successful import, actual primitive execution, result equivalence and accepted environment all distinct.

**Limits:** SNAP source matrix/availability was historical; no fresh external verification or current runtime conclusion. E881 remainder lines110–164 deferred unread including further environment/validation roadmap. Future targeted native examination only by selected operation; no speed ranking.

**Provisional RELATED_TO:** MF-A-0060, MF-A-0062, MF-A-0014. Earlier intake: MDP-G-B02-06, MDP-G-B02-07. Not proven duplicate or prerequisite.

**Reactivation:** When selected mathematical prerequisite, justified source screening or application requires this profile; retain exact source and reason.


## 3. Cross-cutting mathematical assessment

- **Capability and mathematical equivalence:** declared registry capability, import, native graph fidelity, operation parity, actual observed execution and environment acceptance separate. Read-back d∘e=id is a representation condition, whereas operation correspondence requires O(G,q)=h(F(e(G),q_b)) for fixed domain and exact observation. Neither finite case parity nor repeated output implies universal correctness. Preserve alternatives; select by problem, not performance.
- **Eligibility and replay:** ALL, SET(empty), omission and null have different submitted/admitted meanings; legacy projection can collapse distinct plans. Fixed label-set equality can preserve membership but not ordered request, effects, execution or historical publication. Noninjective predecessor projection refutes universal replay when successor observations differ. No cryptographic collision needed. Strict prospective portable grammar is not legacy acceptance policy.
- **Witness and identity:** occurrence identity, content equality, examination event, selected path and published evidence have different cardinalities. Noninjective projection cannot have a full left inverse. Checked path not complete/shortest/actual execution. Separate source-grounded result, registry byte binding, validity, evidence maturity and policy.
- **State and admission:** fixed mathematical input is not equivalent to repeated use of mutable/stateful object. One-shot iterator parity mismatch is a concrete historical source-reported distinction, not proof native adjacency incorrect. Observable exception and effect order must be preserved or explicitly changed. No parity removal, silent coercion or unapproved production refactor.
- **Counters and actual operation:** primitive native adjacency and reference BFS are hybrid; separate entire native algorithm from actual native primitive. Examined events, adjacency retrieval, full audits and parity have different populations. Resource caps for traversal not whole execution bounds. Source paths/hash metadata need independent validated source read, not authority to execute code.

## 4. Historical evidence and explicit residuals

E8.5 lines100–125 reports local NetworkX/SciPy 14/14 parity each over five-node/eight-occurrence fixture, Python3.13.5; three other libraries locally absent and CI pending at that historical checkpoint. ADR-048 and E8.5 SNAP Python3.11 compatibility hold and RDF separation are historical, not freshly verified current facts. E8.8.1 lines15–27 records run44712565739, 26 nodes/41 occurrences, three queries/parity checks, two source reads; required graph_neighbors orchestrator-prefetched. Lines31–51 describe actual succ/pred design rather than library bfs_edges. Proposed repository-backed conformance not a newly replayed result. Preserve later E8.8.1 sections110–164 and all other native/environment sources for later reading; no conclusions from unread ranges.

F2h.2 source run47268712781 reports 1130 targeted/53 independent, 12 new controls, missing/null/empty three normalized requests→two effective classes→same legacy ID; relation-order same eligibility key but distinct legacy IDs, invalid bool step failed attempt not admitted or published. H1–H8 finite specification only. F2f.2 source run47131978330 reports825/53 and seven characterization hypotheses, no full regression or prospective witness implementation acceptance. F2i.1 source run47275288555 failed one shallow-checkout-dependent census while 25 properties measured; corrected run47276861589 reports1170/53, same 25 properties and exact 26 new identities. Both native backends had one-shot parity mismatch (attempt1,success0,failure1,parity failure1) versus reiterable success; no-parity diagnostic not acceptance remedy. R3 fixture isolation correction retained, original artifact scope not erased. These are source-reported historical results, not fresh execution or artifact inspection. No current OI or engineering acceptance change.

Deferred profiles include hybrid numerical representations/side channels, adaptive composite policy and native environment compatibility. Additional historical references (RFC8785/7493, W3C PROV-DM, JSON Schema and installation sources) retained as cited, no fresh verification or claim normative conformance. E881 unread tail, related F2i.2–3, F2g and other operation/backend sources remain preserved. No new source-search programme.

## 5. Status and next bounded package

B04 22 local items, 3 explicitly deferred, 17 distinct provisional existing MF links. Cumulative 71+22=93 local groups across 30 distinct frozen source IDs, not independent mathematical propositions or exhaustive source coverage. B01 two long records and B04 E881 remain partially read; all source aliases and original frozen manifests preserved. [Machine-readable ledger](M1b-B04-graph-items.json). Next suggested batch B05: remaining high-relevance graph computation/verification foundations, including analyzer binding, metamorphic controls and explicit correspondence; then reconcile G-screen coverage and remaining source families before M1c. No M1b completion claim; no canonical allocation, proof, production integration or OI closure. Stop after publication verification.
