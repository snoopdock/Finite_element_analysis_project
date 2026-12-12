# MDP-M1b-B01 — First graph-mathematics extraction batch

2026-12-12 | M1b IN_PROGRESS. M1a frozen at cd2c4769c337ab094e24c8878dc0a305ee8b2800. Source ref stage1/section-uuids 9bd319c3a9942327378735d5f1177d678539ba70. Three source records (within ten-record cap). Initial extraction and provisional crosswalk only. No new proof execution, source literature search, canonical MF allocation, qualification promotion, OI or engineering change. Owner preservation rule governs every item; no discarded topics or source aliases.

## 1. Method and source boundaries

Reopened exact pinned Markdown source records, examined specified relevant sections and preserved all remaining ranges for later reading. Long SCC/BFS documents have appended engineering and literature history; retrieving entire text is not reading all sections. Initial source priority is not a completeness claim. P6f entire record available, primary references previously described at metadata/abstract level; no fresh paper proof or reproduction. Reviewed actual selected MF record bodies 0009,0025,0042,0044,0057,0060,0062,0066,0092,0094,0135,0141,0160 plus heading inventory, not all 169 bodies. Crosswalk 13 distinct existing IDs is proposed RELATED_TO/scope differentiation only, not dependency proof or deduplication. Exact original record/locators retained; extracted statement is own intake reconstruction or formalization question, not quotation or new theorem. All items PENDING; local keys not canonical MF-A IDs.

- **SCC / M1A-E-0447** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md), blob 5ee98f331dcbc2176f44ff94563ef117515867fd. Selected lines 73–97,111–131,180–237,375–429; other ranges deferred (later engineering chronology and source/implementation details remain preserved). READ_SELECTED_EXTRACTED_PARTIAL.
- **BFS / M1A-E-0448** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md), blob 66974134fd42ac107b5522844c7230500217c9b0. Selected lines 24–37,135–173,241–260,320–324; remaining 1146-line record, including bibliography, later engineering research and trace/cap qualification, deferred for later extraction. READ_SELECTED_EXTRACTED_PARTIAL.
- **INT / M1A-E-0513** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f-Literature-Review-and-Finite-Roadmap.md), blob cfbdd525957340ea2a53cb1a03ef83f2bd9bf036. Entire 49-line record retrieved and read for its mathematical basis and references; linked source papers/engineering contracts and later P7 remain deferred. READ_SELECTED_EXTRACTED_IN_DECLARED_SCOPE.

## 2. Initial mathematical intake

23 local records, including definitions, proposition and algorithm candidates, counterexamples, correspondence problems, lower-bound questions and deferred topics. They must be reconciled in M1e and formalized in M2; do not treat them as 23 distinct proven theorems. Local item version v1, source ref and exact location above; preserve future revisions/aliases.

### MDP-G-B01-01 — Reflexive mutual reachability and unique SCC partition

**Source:** SCC, lines 115–117. **Type:** Proposition candidate. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** DISTINCT_SCOPE_REVIEW.

**Extracted/formalized statement:** For finite admitted vertex set V and directed binary support A⊆V×V, define R=A* (zero-length allowed), u~v iff R(u,v)∧R(v,u). Then ~ is an equivalence and its classes uniquely characterize the full SCC partition, including isolates and empty V.

**Scope and remaining qualification:** Use explicit reflexive convention; positive-length self-reachability differs. Exact partition includes unique membership, no empty/foreign blocks. Source uses path concatenation argument; proof review pending.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0044, MF-A-0060.

### MDP-G-B01-02 — Support projection preserves partition, not occurrence evidence

**Source:** SCC, lines 115,235. **Type:** Proposition candidate / counterexample. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** SPECIALIZATION_REVIEW.

**Extracted/formalized statement:** For fixed V and eligibility, c(u,v) is the number of admitted occurrences and A={(u,v):c(u,v)>0}. Same A implies same SCC partition; different multiplicities can leave A unchanged while changing occurrence-sensitive counts or identity inputs.

**Scope and remaining qualification:** Only partition under fixed eligible support. Two identical parallel edges vs one demonstrate loss of occurrence count; report/identity equality needs independent contract. No claim digest necessarily changes (collision possible).

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0009, MF-A-0060, MF-A-0062.

### MDP-G-B01-03 — Cyclic SCC criterion

**Source:** SCC, lines 115. **Type:** Proposition candidate. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** DISTINCT_SCOPE_REVIEW.

**Extracted/formalized statement:** On the full SCC partition of the admitted finite directed support, a block with more than one vertex contains a nonempty directed cycle; a singleton is cyclic iff its vertex has an eligible self-loop.

**Scope and remaining qualification:** Not enumeration of elementary cycles or claim every edge is a defect. Zero-length mutual reach does not establish a cycle.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0044.

### MDP-G-B01-04 — Exact SCC partition by rooted connectivity and acyclic condensation

**Source:** SCC, lines 119–121,192–204. **Type:** Proposition / certificate candidate. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** POTENTIALLY_DISTINCT_CERTIFICATE.

**Extracted/formalized statement:** For a proposed exact partition of V, require for each block root-directed outward and inward spanning witnesses (actual admitted endpoints/occurrences and decreasing parent ranks) and a strict increasing quotient rank on every cross-block edge. Existence of these certificates iff the partition is the true SCC partition.

**Scope and remaining qualification:** Check raw cover before normalizing, all cross-block edges, witness orientation and ranks, exact fixed input. Strong connectivity alone allows split SCCs; quotient acyclicity alone permits overmerge. Source provides necessity/sufficiency sketch, finite 531/2595 experiment, not qualified proof.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0044, MF-A-0042, MF-A-0094, MF-A-0135.

### MDP-G-B01-05 — Certificate checking versus actual graph work

**Source:** SCC, lines 119,125. **Type:** Algorithmic bound candidate. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** DISTINCT_COST_MODEL_REVIEW.

**Extracted/formalized statement:** Indexed exact SCC certificate checks can be O(n+m) in admitted vertex and occurrence counts under bounded primitive lookup/arithmetic, while sorting and payload validation add cost. Repeated component-by-occurrence scan may require O(km) membership tests.

**Scope and remaining qualification:** Separate abstract operation counts, data representation, actual sorting, payload lengths, hashes, allocation and I/O. Source cost sketch; no actual bound on whole engine runtime.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0025, MF-A-0160.

### MDP-G-B01-06 — Two-pass DFS/Kosaraju stable-loop invariants

**Source:** SCC, lines 182–188. **Type:** Algorithmic refinement conjecture / obligations. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** POTENTIALLY_DISTINCT_ALGORITHM.

**Extracted/formalized statement:** At stable first-pass loop heads discovered vertices partition into completed and distinct active frames, active stack follows directed edges, cursor prefix already discovered; unique finishing order covers V. For distinct true SCCs C→D, max finish rank(C)>max finish rank(D). Reverse search in decreasing finish order on unassigned vertices returns exactly one SCC and emits a topological block order in this particular algorithm.

**Scope and remaining qualification:** Do not assert transient microstates or all native outputs follow this order. Need general proof of invariants, finishing rank and refinement to concrete iterative code; source evidence finite, abstract Why3 proof not deployed Python proof.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0092, MF-A-0094, MF-A-0060.

### MDP-G-B01-07 — Exact SCC merge after one support insertion

**Source:** SCC, lines 224–226. **Type:** Proposition candidate. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** POTENTIALLY_DISTINCT_UPDATE.

**Extracted/formalized statement:** Fix V and eligible binary support; old condensation DAG D. Insert new support arc a→b with old blocks X,Y. If X=Y or Y cannot reach X in D, partition unchanged. Otherwise merge exactly Reach_D(Y)∩CoReach_D(X), both including zero-length reach; all other blocks unchanged.

**Scope and remaining qualification:** Single support insertion, not arbitrary occurrence addition or batch/scope/label change; quotient edges/rank may change. Source proof sketch and finite toggle experiment; general proof still pending.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0044, MF-A-0057, MF-A-0094.

### MDP-G-B01-08 — Exact SCC restriction after one support deletion

**Source:** SCC, lines 224–226. **Type:** Proposition candidate. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** POTENTIALLY_DISTINCT_UPDATE.

**Extracted/formalized statement:** Fix V and eligible binary support. Removing an inter-block support arc cannot change SCC membership. Removing an internal support arc can split only that old block; compute SCCs on the induced surviving support of that block, preserving all other blocks.

**Scope and remaining qualification:** Deletion means last admitted occurrence of support pair; no mixed/scope/vertex changes. Batch updates require current sequential state or exact recomputation. Source finite comparison shares closure primitive for deletion.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0044, MF-A-0066.

### MDP-G-B01-09 — One graph edit can have global component impact

**Source:** SCC, lines 226. **Type:** Counterexample candidate. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** DISTINCT_COUNTEREXAMPLE_REVIEW.

**Extracted/formalized statement:** A directed chain of arbitrary length on n≥2 vertices has singleton SCCs; adding final→initial closes a directed cycle and merges all n blocks; deleting that support arc splits them again.

**Scope and remaining qualification:** Refutes a fixed local affected-radius or small-output-change assumption under these inputs; not a universal dynamic-algorithm lower bound. Keep deferred incremental complexity literature.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0066, MF-A-0160.

### MDP-G-B01-10 — SCC reuse requires separate support and evidence contracts

**Source:** SCC, lines 229–237. **Type:** Correspondence / formalization problem. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** RELATED_CORRESPONDENCE.

**Extracted/formalized statement:** Define occurrence-level support delta by threshold c(u,v)>0; transitions 2→1 versus 1→0 differ. Partition reuse conditional on exact admitted V/support equivalence or checked delta; occurrence/report reconstruction, fresh source/context admission, caps and receipt identity separate.

**Scope and remaining qualification:** Old partition equality does not imply unchanged report, order, scan acceptance, evidence or authority. Source-specific identity/cap/replay observations are not general theorem. Deferred dynamic maintenance pilot retained.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0009, MF-A-0060, MF-A-0062, MF-A-0066, MF-A-0135.

### MDP-G-B01-11 — Oriented occurrence traversal and effective selector

**Source:** BFS, lines 135–141. **Type:** Definition / formalization. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** DEFINITION_REVIEW.

**Extracted/formalized statement:** Admitted finite directed attributed multigraph M=(V,E,src,tgt,rel,payload) with unique occurrence tokens, actual ordered eligible incidence lists C(u), root s, admitted effective relation set R, direction OUT/IN/BOTH. BOTH includes two directions of nonloop token and one incidence for loop; binary support H forgets multiplicity/order. None means all, empty means none. δ(s,s)=0.

**Scope and remaining qualification:** Fixed stable snapshot/selector and complete eligible lists. Raw API coercion/stateful selectors outside profile; order and occurrence identity not inferred from digest. Distinguish E* distances from MF-A-0044 E+.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0044, MF-A-0060, MF-A-0062.

### MDP-G-B01-12 — Shortest first discoveries and exact exhausted radius

**Source:** BFS, lines 143–147. **Type:** Proposition / algorithm correctness candidate. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** POTENTIALLY_DISTINCT_BFS.

**Extracted/formalized statement:** In static finite admitted unit-hop traversal using FIFO, mark before enqueue, complete ordered eligible adjacency, no skipped work followed by resumption, root label 0 and parent label increments by one: every discovered label is shortest-hop distance, including successful stopped prefix; on clean exhaustion with depth D, reached set is {v:δ(s,v)≤D}.

**Scope and remaining qualification:** D=∞ gives full reflexive reach set. Interruption caps stop entire walk; no claim under mutations, missing adjacency, alternative scheduling or skipped expansion. Root may be excluded from published hits but belongs to internal S. Proof sketch in source.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0044, MF-A-0042, MF-A-0094.

### MDP-G-B01-13 — Exact shortest-distance/radius certificate A

**Source:** BFS, lines 151–157. **Type:** Proposition / certificate candidate. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** POTENTIALLY_DISTINCT_CERTIFICATE.

**Extracted/formalized statement:** Let S⊆V contain s, d(s)=0, every v≠s has positive integer d(v)≤D and an eligible oriented parent from u∈S with d(v)=d(u)+1. Every independently enumerated admissible incidence out of u∈S with d(u)<D has v∈S and d(v)≤d(u)+1. Existence of such a certificate iff S is exact radius and d exact distances.

**Scope and remaining qualification:** Parent descent gives upper path bound; independently checked closure/inequality forces shortest paths included. D=∞ tests every reached outgoing incidence. No unique parent or observed examination proof. Need exact admissible inventory and theorem review.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0042, MF-A-0044, MF-A-0094.

### MDP-G-B01-14 — Partial reachability witnesses do not establish completeness

**Source:** BFS, lines 147,254. **Type:** Proposition specialization / negative boundary. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** REUSE_SCOPE_EXTENSION.

**Extracted/formalized statement:** A_partial for truncated admitted traversal checks valid discovered domain, individual shortest labels and valid parent paths against independent oracle; absence of target is not nonreachability or radius completeness unless separate exact negative proof.

**Scope and remaining qualification:** A_partial weaker than exhausted certificate A; partial positive witness can remain valid. A cutoff flag, failure, empty hit list or meeting numeric cap does not itself prove closure.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0025, MF-A-0042, MF-A-0094, MF-A-0141.

### MDP-G-B01-15 — Distinguish radius certificate A, ordered execution prefix B and actual observation C

**Source:** BFS, lines 159–161,252–260,322. **Type:** Formalization / correspondence problem. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** RELATED_CORRESPONDENCE.

**Extracted/formalized statement:** A verifies mathematical result, B validates permitted event prefix for fixed ordered source/request and independent next-event relation, C binds reached actual operation, return tokens, effect events, version and trusted observer. A fabricated conforming B may satisfy A/B without real backend invocation.

**Scope and remaining qualification:** B includes retrieval vs examination, step cap before increment, visited cap after examination/projecting, phase faults and terminal state. C is external correspondence under declared trust and completeness/noninterference, not another mathematical result predicate. No execution proof from hash, counters or shared parity.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0062, MF-A-0092, MF-A-0135.

### MDP-G-B01-16 — Finite traversal transition counts and path-copy cost

**Source:** BFS, lines 149. **Type:** Algorithmic bound candidate. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** DISTINCT_COST_MODEL_REVIEW.

**Extracted/formalized statement:** For fixed finite admitted graph and complete finite adjacency lists, mark-on-discovery bounds dequeues by |V| and candidate iterations by Σexpanded |C(u)|, ≤|E| for OUT/IN and ≤2|E| for BOTH (subtract eligible loop count when all endpoints expand). Copying all parent paths can be Θ(n²) total path length on chain.

**Scope and remaining qualification:** Counts abstract steps/records under explicit unit-cost assumptions, not all CPU/RSS/wall time; arbitrary callback, retrieval, hashing, selector, sorting, serialization and exceptions require separate contract. Source bound sketch.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0025, MF-A-0160.

### MDP-G-B01-17 — Support and sorted payload fingerprint do not determine exact occurrence-order trace

**Source:** BFS, lines 26–32,137–139,165–167. **Type:** Counterexample / representation hypothesis. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** SPECIALIZATION_REVIEW.

**Extracted/formalized statement:** In fixed eligible graph, equal-key parallel occurrences can retain provider order under stable sorting; permuting those occurrences preserves support and an order-independent canonical serialization but may change selected parent occurrence and event/evidence order.

**Scope and remaining qualification:** Source reports this boundary, mathematical witness to be formulated with distinct payloads and exact stable tie order. No blanket permutation invariance for full output; actual legacy serializer/occurrence mapping must be checked. Digest collision-free equality not assumed.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0009, MF-A-0060, MF-A-0062.

### MDP-G-B01-18 — Observable transitions cannot disappear through stuttering or deferred effects

**Source:** BFS, lines 243–258. **Type:** Formalization / refinement obligation. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** RELATED_CORRESPONDENCE.

**Extracted/formalized statement:** Concrete-to-abstract relation at stated stable phase boundaries requires concrete steps map to zero or more permitted abstract steps while preserving observable event order; stutter cannot conceal effect/fault. Moving synchronous evidence projection after traversal may alter exception/counter/order behavior unless purity/totality or authorized semantic change proved.

**Scope and remaining qualification:** Refinement, termination/divergence and exception preservation distinct. Source describes candidate exclusion test, not a proof of concrete implementation. Retain alternatives rejected for present compatibility as deferred profiles.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0092, MF-A-0060, MF-A-0135.

### MDP-G-B01-19 — Exact deterministic mutable-state change detection worst case

**Source:** INT, lines 24. **Type:** Conjecture / lower-bound formalization. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** POTENTIALLY_DISTINCT_LOWER_BOUND.

**Extracted/formalized statement:** Source lower-bound claim: S independently changeable identity-affecting inspectable locations, no trusted index or other distinguishing evidence, stable admissible values. Any exact deterministic equality/change detector that would accept equality but can leave a relevant location uninspected has indistinguishable states differing only at that location; worst-case Ω(S) inspections under location-probe model.

**Scope and remaining qualification:** Define exact baseline, admitted independent changes, probe/adversary model, equality vs digest semantics, unit probe cost and stable observation. Not universal cryptographic lower bound, no claim of collision-free legacy hash. Needs formalization and independent proof.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0009, MF-A-0060, MF-A-0062.

### MDP-G-B01-20 — Repeated k live integrity checks

**Source:** INT, lines 24. **Type:** Conjecture requiring additional assumptions. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** SCOPE_CLARIFICATION_REQUIRED.

**Extracted/formalized statement:** Source states Ω(kS) worst-case repeated checks under same assumptions. Treat as separate formalization: need k independently relevant observation boundaries where unmediated admissible changes may occur, no trusted event/version evidence or proved immutability, each comparison exact and required.

**Scope and remaining qualification:** Single-check Ω(S) alone does not establish Ω(kS) for a genuinely immutable snapshot, amortized trusted index or no mutation opportunity. Do not silently strengthen lower bound; retain original and narrower proof obligation.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0009, MF-A-0060, MF-A-0062.

### MDP-G-B01-21 — Ordered exact witness sufficient but not necessary for canonical serialization equality

**Source:** INT, lines 24–26. **Type:** Proposition / correspondence hypothesis. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** SPECIALIZATION_REVIEW.

**Extracted/formalized statement:** Under supported typed payload grammar and exact legacy serializer, equal ordered witness implies equal canonical serialization; converse not required (different ordering can serialize canonically equal). Candidate witness costs O(S) inspections/storage under bounded primitive costs; variable-size values/sorting add cost.

**Scope and remaining qualification:** Need explicit witness map, serializer domain, type-sensitive equality and conditional result proof. Digest equality not exact content equality; no blind use of ordinary dict equality, shallow freeze, generation counter or hash as complete mutation detector.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0009, MF-A-0060, MF-A-0062.

### MDP-G-B01-22 — Incremental result must correspond to clean rebuild

**Source:** INT, lines 24–26,45. **Type:** Correspondence / application hypothesis. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Route:** RELATED_CORRESPONDENCE.

**Extracted/formalized statement:** Candidate contract R_inc(G,Δ,q)=R_rebuild(G+Δ,q) for exact admitted graph delta/query and declared full protected result observation (including order, evidence, budget/refusal, provenance and incompleteness), independent rebuild oracle.

**Scope and remaining qualification:** Not proof every incremental method satisfies equality; need exact Δ, source/identity version, observations, dependency completeness, cancellation and authorization. Existing MF-A-0066 addresses narrower raw-label rule deletion, not all graph computations.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0060, MF-A-0066, MF-A-0062.

### MDP-G-B01-23 — Persistent snapshots, authenticated deltas and unmediated alias mutation

**Source:** INT, lines 9–18,20,26,45. **Type:** Formalization / deferred research topic. **Disposition:** PENDING; DEFERRED_WITH_REASON. **Route:** DEFERRED_WITH_REASON.

**Extracted/formalized statement:** Preserve literature leads on immutable/versioned snapshots, structural sharing, linearizability, self-adjusting computation, demand-driven dependencies, incremental graph computation, incremental cryptography and mutation journals. Define future model of ownership, reachable mutable state and trusted update mediation before applying persistence or incremental identity results.

**Scope and remaining qualification:** Separate update-known-delta from detecting unmediated changes; read-only view/frozen wrapper may expose mutable nested data. Original P7 separate research only; no new architecture, code or source theorem verification. Deferred until selected operation or applicability requires it.

**Provisional canonical crosswalk (RELATED_TO, not proven duplicate or prerequisite):** MF-A-0062, MF-A-0066, MF-A-0009.


## 3. Historical evidence and deferred material

SCC §11.3 lines194–222 reports 531 finite labelled directed support graphs n=0..3, 2595 partition candidates, 531 accepted and2064 rejected, 4674 single-pair toggles with728 merges and728 splits; shared deletion closure primitive, no runtime benchmark or general proof. §22–23 recorded actual measured extraction and precise deferral E/D without complete regression R. Historical results preserved as source-reported evidence; not replayed or reaccepted in MDP. SCC §7.1 lines81–94 preserves Tarjan, Chen/Lévy Why3, Tarjan/Zwick, Lammich, Chen et al., McConnell certifying algorithms, Alkassar et al., generic graph interfaces, metamorphic/bounded exhaustive tests and incremental/decremental SCC papers. Retain all references including P1/P2 longer-term methods; no new literature search or mandatory choice of proof assistant, native implementation, dynamic algorithm or data structure. Source P2/advanced dynamic SCC and OI-10/14 certificate construction deferred until selected graph operation needs them; exact source locator, scope and reactivation condition retained.

BFS §10.3–10.6 and §11.6–11.7 distinguish ordered graph input, abstract proof, result/prefix/observed execution, incomplete evidence, actual callback/error/refinement. Original §10.2/§11.2–11.5 bibliography, all further engineering observations and later F2k appended sections remain queued/deferred for subsequent batches; source metadata preserved with exact blob and line envelope. Do not delete alternatives A/B/C/D/E because one was not selected for original engineering compatibility. Reopen when operation, alternate profile or correspondence work warrants. No fresh native execution, code reading or proof assistant replay.

P6f literature register SG-P01–P10 (lines9–18) remains linked including performance/evaluation methodology, build systems and concurrency, whether or not relevant today. Technical refs line20 include Merkle proofs, shallow freeze/read-only views, GraphBLAS, cgroup/perf/pyperf/runner guidance. Preserve deferred formal questions (persistent graphs, update mediation, trusted journal, dependency completeness, linearizability, measurement uncertainty); original P7 is not authorized by MDP. Source §24–26 distinguishes mathematical lower bound from empirical reductions/time estimates; 480s margin and 600s hard engineering bound are not mathematical guarantees or new MDP resource policy. No actual causal diagnosis or reliability inference from prior paired trials. Reopen for A-stage relevance, not automatically.

## 4. Cross-stream distinctions and next work

SCC reflexive reachability cannot silently reuse the positive-length MF-A-0044 definition; candidate certificates for SCC partition and bounded BFS radius are distinct from generic least closure or goal-free inductive cover, though related. MF-A-0066 proves a particular raw-label dependency-frontier reset profile, not all graph incremental computations. MF-A-0092 concerns two fixed tiny programs, not a general concrete refinement theorem. MF-A-0135 is scoped rewrite-receipt policy, not actual execution attestation. These boundaries prevent duplicate or overgeneralized canonical claims. Preserve all prior MF records and source history; possible genuinely distinct new candidates to assess after broader G/L/S intake.

Important source ambiguity flagged: repeated k checks Ω(kS) needs separate probe/adversary model and no trusted reuse/immutability assumptions; single-check argument does not alone imply it. Keep original assertion, formalization question, and narrower possible statement. Likewise complete partition/shortest path correctness cannot confer semantic authority, and source/effect history cannot be inferred from correct endpoint.

[Machine-readable local extraction ledger](M1b-B01-graph-items.json) records 23 local items, statuses, source/line/route and scopes. All unexamined portions, advanced methods and temporarily impractical questions remain retained/deferred with reasons; reactivation when later source screening, needed premise or selected application requires. This batch does not close M1b or M1. Next finite G batch to select from frozen G_SCREEN manifest and unresolved sections, then GLB and semantic reconciliation. No proof qualification, new production code, register status, official OI or scope waiver. No deletion. Stop this bounded batch after publication verification.
