# MDP-M1e-B3 — Evidence identity, provenance, dependency and incremental validity

Date: 2026-12-17. Scope: bounded research reconciliation; not admission, engineering or production validation.
Baseline: `90992a1a898137f66e701381c332f4c5831571aa` (main); engineering branch read-only `7afb9f618333c403543e24fa8daff322065a2870`. Predecessors B1 and B2 remain unchanged.

## 1. Inventory and method

All 660 provisional groups (G129/L129/S397/X5), 169 canonical atomic groups and 452 historical routing rows remain frozen and PENDING where applicable. 577 queued / 83 deferred. The packet selects 39 distinct previously unselected IDs (G16/L8/S14/X1; 36 queued / 3 deferred); total B1–B3 =108, remaining 552. Selection is coverage of candidate IDs, not semantic-family closure. Five scoped specializations, six component-only equivalences, 25 related and three deferred relations are hypotheses with explicit conditions, not merging instructions. Original statements, limitations, local and canonical references and work statuses are preserved in the companion machine ledger. Identity (6), incremental (8), dependency (4), freshness (4), support (10), consistency (6), authority (1) are packet-level primary labels, not disjoint mathematics.

Method: exact frozen ledger IDs and blob hashes; inspect selected statements and targets; distinguish carrier, observation, operations and assumptions; reopen eight exact historical blobs and compare claims against counterexamples; record obligations and detached finite discriminators. No new literature or source-wide rereading in this bounded internal pass.

## 2. Identity, provenance and dependency

Separate content identity, occurrence identity, version identity, source origin and execution/receipt identity. Equal bytes or a canonical content key cannot authorize a different occurrence or execution. Compatible keyed row union is idempotent on rows, not a license to discard origin multiplicity: two origins supporting one fact behave differently under withdrawal from one origin versus withdrawal of the only origin. A matching digest is not itself authentication, atomic publication, source truth or policy approval. Declared-only, explicitly replayed, and cross-store atomic states must stay distinct. E-0239 does not establish external LFS/submodule or source trust; E-0505's journal fixture does not establish Windows, crash/power or arbitrary fault coverage.

Let D contain edges dependent → dependency. For change set C, the reverse reachable cone (including C for inclusive invalidation) is a conservative affected set if relevant dependency edges are complete and the change set is exhaustive. For G-B03-11's nonroot convention, omit the starting root explicitly. Reachability is not evidence that every member actually changed, nor does no path justify no effect when dependencies are incomplete. Premise → head is the opposite orientation used for Horn rule-effect propagation below. Document orientation at interfaces.

A witness for one existing path s→a→t remains valid after insertion s→t, while the shortest path changes. A selected witness alone therefore cannot certify absence, optimality, tied alternatives or a complete incremental scheduling frontier. This distinction is supported by E-0464's historical OI-09 comparisons: explicit replay versus fresh calculation and planner contrasts; a hidden frontier can leave CURRENT incorrectly. The selected recorded replay and planner results are historical characterization, not a diagnosis of the present stage1 branch. E-0628 is planner evidence, not execution evidence. E-0234 distinguishes preflight from replay after source changes; neither implies cross-ledger atomicity.

Write W for a specified protected semantic observation (answer, ordering, witness coverage, status and other contract fields as applicable). For a source/version change, require W(R_inc)=W(R_rebuild) under the same admitted inputs, operation and observation contract, with completeness of scheduled effects checked separately. Do not equate execution IDs: each distinct attempt needs its own valid receipt. B1 operation-relative kernels and B2 directional coverage govern which fields may be compared. A preserved partition does not prove a preserved occurrence-level report; a support multiplicity change 2→1 preserves edge presence, while 1→0 may change that partition. Equal content is not reauthorization.

## 3. Freshness is a closure property, not truth

On a finite dependency DAG use FRESH=0, UNKNOWN=1, INVALIDATED=2, with local status at each vertex and recursive status equal to the maximum over its inclusive reachable dependencies. This is equivalent to the bottom-up maximum recurrence; induction in reverse topological order proves it for a complete DAG. Missing or mismatched manifest information must not become FRESH. An explicit empty manifest is a declared terminal (subject to verified manifest and source context), not missing information and not proof of authenticity. Local completeness does not establish recursive completeness. E-0315 records invalidation dominance over unknown on DAGs and UNKNOWN for cycles, but does not disambiguate mixed cycles and reachable invalidation; hold cyclic input outside the proved profile and report known invalidation evidence separately pending an explicit policy.

Freshness concerns specified source/context and ledger state, not scientific truth. E-0317's optimistic version-bracketing can identify overlapping stable observation intervals when independently verified version tokens cannot roll back or exhibit ABA and observations are valid over their bracket. It does not create an atomic snapshot, authenticated source, or guarantee after the final check. Treat missing version evidence and unknown transitive provenance as epistemically neutral, not contradiction.

## 4. Positive grounded support and incremental validity

Fix a finite atom set V, assumption-token inventory A, permanent seeds P0, and positive Horn rules R. For environment E ⊆ A, let L_R(E) be the least closure of P0 plus the seeds enabled by E. Raw support U_x = min_{⊆}{ E | x ∈ L_R(E) }, with antichain normalization. OR is minimal union; AND is minimal pairwise union-product of supports. Empty label ∅ (no derivation) differs from {∅} (unconditional derivation). For explicit contradiction atom ⊥, let N=U_⊥. An environment is consistent iff no n∈N satisfies n⊆E. Consistent support is the filtered raw support; do not overwrite raw support with that projection because deleting a nogood can restore formerly excluded supports. Consistency status is distinct from authority or remediation policy.

**Add-only.** For R⊆R′ and fixed seeds/inventory, least closures grow monotonically. Reuse complete raw support, introduce the new rules, saturate to a fixed point and normalize; soundness follows because all retained derivations remain valid, completeness because the final fixed point contains seeds and closes every new rule. Reapply consistency globally if contradiction changes; accepted supports need not grow.

**Rule deletion.** For R′⊆R, let F include heads of removed rules and all their descendants through the complete old premise→head graph. Retain raw support outside F; reset F to original seeds and resaturate R′. No rule feeding an outside head can depend on a premise in F, and no removed rule has outside head, so outside closure is unchanged by induction on finite iterations. Retained outside facts and original seeds are sound under R′; saturating from them yields precisely the new least closure. Repeat per environment for raw supports. Reproject consistency globally even when a changed contradiction has no ordinary rule path to a particular atom. This argument assumes fixed finite inventory, positive Horn meaning, complete graph and exact old raw support; it does not extend automatically to seed removal, signed/default rules, external dependency changes or incomplete inventory. Use clean rebuild if assumptions cannot be demonstrated.

Self-supporting cycles cannot generate grounded facts without seeds. Boolean truth saturation is different from multiplicity/semiring provenance; a finite truth closure may admit infinitely many derivation trees. For finite signed rule dependencies, integer stratification of edges (positive nondecreasing, negative strictly increasing) exists iff no negative edge lies inside an SCC: necessity by summing inequalities on a cycle; sufficiency by assigning levels on the condensed DAG. This is only a graph stratification test, not a general default-logic semantics. M-0061's historical S08-B2 supports the raw/pruned separation and positive deletion scope; its historical 16 environments × five versions were not rerun here.

The expression AND over k independent pairs of alternative assumption roots has 2^k minimal explicit supports; this is a combinatorial output lower bound for that representation, not a runtime benchmark. Shared roots matter: for r∧(a∨b), minimal disabling cuts are {r} and {a,b}; alternative proofs do not imply independent support or probability. Maintenance, evidence policy and authority are distinct functions.

## 5. Selected reconciliation

| Candidate | Primary topic | Scoped relation | Reason | Outstanding obligation |
|---|---|---|---|---|
| MDP-G-B01-10 | INCREMENTAL | SPECIALIZES_UNDER → MF-A-0060 | SCC partition depends on eligible vertex/support profile; count 2→1 preserves support, 1→0 need not. Report/evidence identity not same kernel. | Qualify exact support delta and separately reconstruct occurrence/report and receipt. |
| MDP-G-B01-19 | IDENTITY | RELATED_TO → MF-A-0009 | Unprobed independently variable location can distinguish states with same transcript; exact deterministic equality detection needs all relevant probes in worst case. | Specify probe model, stable state, constant unit cost; no digest lower bound or trusted-index claim. |
| MDP-G-B01-22 | INCREMENTAL | RELATED_TO → MF-A-0066 | Clean-rebuild equivalence is wider operation-specific obligation; 0066 proves candidate only for raw positive rule deletion. | Separate exact delta, semantic observation, receipt/attempt identity and cancellation profile; independent oracle. |
| MDP-G-B01-23 | IDENTITY | DEFERRED_RELATED → MF-A-0062 | Persistent immutable snapshots and trusted mediated delta differ from inspection of mutable aliases. | Keep deferred; ownership, mutation feed, authenticated update, linearization and atomicity are not established. |
| MDP-G-B02-10 | DEPENDENCY | RELATED_TO → MF-A-0060 | Structural graph change and reverse reach are review leads relative to declared directional relation, not entailment or causal dependency. | Compare exact snapshots, selector and context, actual dependency semantics before authority. |
| MDP-G-B02-20 | IDENTITY | RELATED_TO → MF-A-0135 | Compatible typed ID-map union preserves unchanged base and exact additions; frame/delta check is special construction, not full proof receipt or DPO. | Validate unique raw keys, endpoints, occurrence semantics and independent contribution; no inference from receipt alone. |
| MDP-G-B02-21 | IDENTITY | SPECIALIZES_UNDER → MF-A-0060 | Compatible union idempotence for row-map observation, not replay attempt, receipts or changed context. | Reject incompatible same key, bind exact input/contribution and historical event identity. |
| MDP-G-B02-23 | IDENTITY | RELATED_TO → MF-A-0062 | Derived content identity does not confer captured snapshot identity or expanded coverage. | Require independent state capture, consumer rebinding and authority; no automatic migration. |
| MDP-G-B03-11 | DEPENDENCY | RELATED_TO → MF-A-0066 | Reverse traversal on dependent→dependency equals nonroot predecessor cone; raw label reset uses premise→head orientation and removed heads inclusive, different root convention. | Preserve relation direction and explicit root policy, actual dependency completeness separate. |
| MDP-G-B03-15 | INCREMENTAL | RELATED_TO → MF-A-0009 | Unchanged selected witness and changed optimal observation show nonconstant target on witness-projection fibers. | Full relevant frontier for shortestness, absence and ties; fixed eligible unit-hop operation. |
| MDP-G-B03-16 | FRESHNESS | RELATED_TO → MF-A-0069 | Invalidation changes current reliance, not mathematical truth or old evidence existence; review closure may overschedule. | Separate historical valid receipt, currentness and independent authority. |
| MDP-G-B03-20 | FRESHNESS | RELATED_TO → MDP-X-M1EA-03 | Local manifest-integrity predicate distinct from recursive closure; exact empty explicitly declared terminal vs missing. | Do not equate local FRESH with closure or live source freshness; pin exact ledger version. |
| MDP-G-B03-21 | FRESHNESS | RELATED_TO → MF-A-0062 | Existential invalidation flag monotone within fixed event history; reissue new identity; content restoration not same event. | Actual append-only protection, trusted history, replay identity and transaction outside theorem. |
| MDP-G-B03-24 | DEPENDENCY | DEFERRED_RELATED → MF-A-0066 | Traversal over declared graph cannot discover all actual semantic dependencies or authenticate changes. | Keep deferred; model completeness, trusted feed and live revision; use conservative recheck. |
| MDP-G-B06-01 | INCREMENTAL | RELATED_TO → MDP-G-B03-15 | Historical false-CURRENT cases show witness frontier insufficiency for hidden path appearance/shortening; old report is not current stage1 diagnosis. | Retain historical negative characterization; distinguish explicit replay from planner coverage. |
| MDP-G-B06-02 | INCREMENTAL | SPECIALIZES_UNDER → MF-A-0060 | Conservative schedule all supplied predecessor-bound observations on all detectable relevant changes; no-op safe only under sufficient kernel and fixed context. | No omitted artifact coverage, no source hidden change; scheduling not execution/admission. |
| MDP-L-B02-07 | SUPPORT | EQUIVALENT_UNDER_COMPONENT → MF-A-0002 | Same fixed finite positive least closure; no seed means a mutual support cycle can be a nonleast fixed point. | Grounded receipt and full saturation separate; no unrestricted recursive SHACL/default semantics. |
| MDP-L-B02-08 | SUPPORT | RELATED_TO → MF-A-0043 | Signed stratification feasibility by no negative edge within SCC, levels on condensed DAG; positive least scheduling only within declared stratum. | Not general nonmonotone semantics or proof all negative cycles invalid. |
| MDP-L-B02-11 | SUPPORT | SPECIALIZES_UNDER → MF-A-0075 | For complete positive root kernels, support survives iff a kernel disjoint from deletion set remains. | Rule deletion not just root deletion unless rule tokens modeled; alternatives must be complete. |
| MDP-L-B02-23 | INCREMENTAL | RELATED_TO → MF-A-0053 | Source transform and graph transform must commute under declared observation; incremental rebuild and source realization separate. | No synthetic graph mutation as evidence of actual source repair. |
| MDP-L-B04-22 | SUPPORT | RELATED_TO → MF-A-0063 | Semiring polynomial provenance retains alternative multiplicity while antichain idempotent Boolean availability forgets it. | Restrict algebra and tokens; no probability independence or unrestricted recursive evaluation. |
| MDP-L-B04-23 | SUPPORT | DEFERRED_RELATED → MF-A-0063 | Finite raw support may coexist with infinite derivation trees from recursive rules; Boolean fixpoint not enumeration of all proofs. | Keep deferred formal series and ω-continuity research; no naive repeated-path counting. |
| MDP-L-B04-24 | SUPPORT | EQUIVALENT_UNDER_COMPONENT → MF-A-0030 | Same r∧(a∨b) three-root Boolean family and inclusion-minimal cuts {r}, {a,b}; no second independent proof result. | Retain historical eight controls as lineage, no probability/common-mode inference. |
| MDP-L-B05-09 | DEPENDENCY | RELATED_TO → MF-A-0061 | Reusable template withdrawal removes dependent reasons; conclusions may survive alternate grounded support after recheck. | Complete actual reverse dependencies and authoritative currentness; no count-as-independence. |
| MDP-S-B05-09 | CONSISTENCY | RELATED_TO → MF-A-0067 | A conditional blocker is not all-support withdrawal; empty nogood admits no environment; cannot hit it by selecting assumptions. | Retain residual conditional proof and exact context; defaults/CP calculus remain gated. |
| MDP-S-B05-10 | SUPPORT | RELATED_TO → MF-A-0063 | Compact rule family yields 2^k minimal explicit supports; raw label finite progress does not guarantee practical output size. | Sperner upper bound separate; not complexity lower bound on compressed representations. |
| MDP-S-B05-11 | CONSISTENCY | RELATED_TO → MF-A-0064 | For old good E, single added a, and fixed complete N, new conflict must include a; indexed check exact in this profile. | No stale/incomplete N/index; changed rules or multi-add require recheck or proof. |
| MDP-S-B12-02 | SUPPORT | RELATED_TO → MF-A-0002 | For closure operator L and F⊆G⊆L(F), L(G)=L(F), no raw grouped-firing reachability implied. | No deletion/profile changes; distinguish logical saturation from action reachability. |
| MDP-S-B12-09 | SUPPORT | EQUIVALENT_UNDER_COMPONENT → MF-A-0042 | Sound derivability and complete closedness jointly certify exact least closure; neither alone suffices. | Require independently complete grounding, seed inclusion and source/authority separately. |
| MDP-S-B19-08 | CONSISTENCY | EQUIVALENT_UNDER_COMPONENT → MF-A-0064 | Exact raw minimal supports plus exact nogood filter under fixed finite positive profile correspond to consistent labels; 0063 raw construction separate. | Actual proof receipts, scope and consistency rule semantics independent. |
| MDP-S-B19-09 | INCREMENTAL | RELATED_TO → MF-A-0066 | Deletion reset/full rebuild overlap only fixed rule-deletion raw labels; insertion 0065 and global nogood reprojection 0064; version and receipt extra. | Complete frontier and seed/profile stability; no arbitrary default/update generalization. |
| MDP-S-B19-11 | AUTHORITY | EQUIVALENT_UNDER_COMPONENT → MF-A-0070 | Maintenance determines eligible support structures, not unique selected commitment or best repair. | Authorized preference and protected constraints external; hold under uncertainty. |
| MDP-S-B22-10 | SUPPORT | EQUIVALENT_UNDER_COMPONENT → MF-A-0063 | Antichain OR/AND raw least fixed point identical on declared finite positive profile; consistency filtering 0064 separate. | Do not infer independent evidence/probability; exact coverage and source grounding. |
| MDP-S-B22-11 | CONSISTENCY | RELATED_TO → MF-A-0067 | Pruned supports or subsumed nogoods may reappear after rule deletion; raw labels and complete rule inventory necessary or rebuild. | CP and defaults not transferred; no historical receipt revival. |
| MDP-S-B23-07 | IDENTITY | RELATED_TO → MF-A-0062 | Equal bytes with repeated occurrences can admit several order-preserving alignments, not persistent identity; provenance origin distinct. | Independent occurrence/version linkage, preserve ambiguity rather than assume tie-break describes history. |
| MDP-S-B25-19 | INCREMENTAL | SPECIALIZES_UNDER → MF-A-0066 | Clear descendants of removed roots under complete dependency graph; analogous reset proof requires explicit seed changes; 0066 proper rule-deletion case fixed seeds. | Formalize seed-removal extension separately; CP residual dependencies not the same reset result. |
| MDP-S-B25-21 | CONSISTENCY | RELATED_TO → MF-A-0067 | Learned exclusions depend on residual conditional proof and authority; removing contradiction rule can invalidate a nogood, enabling previously excluded environments. | Preserve history and recheck scoped conditional proof, do not claim general Doyle runtime. |
| MDP-S-B26-10 | CONSISTENCY | RELATED_TO → MF-A-0069 | Cached compiled rules, indexed nogoods and lazy completion need version/coverage and proof receipts before admission; GC may lose lineage. | No unsupported repeat-free or actual implementation claim. |
| MDP-X-M1EA-03 | FRESHNESS | RELATED_TO → MF-A-0069 | Recursive manifest freshness stricter than local. On DAG invalidated dominates unknown, fresh requires all reachable closed manifests. Mixed cycle/invalidation case not settled by source. | Keep 0069 label completion separate from graph closure; explicitly refuse cyclic profile or declare policy before admission. |

## 6. Frozen source overlay

- M1A-M-0061 — `docs/research/semantic-engine/S08-B-B2-LR1-truth-maintenance.md`, blob `df111568fb2baf7e14757566bc32c75abe1b5178`, ref `2c308643cd677ac554170c102f4c5d2613e09b21`; READ_PARTIAL → READ_PARTIAL_TARGETED_B3; 3–59 (selected source/maintenance scope, formulas, sequence).
- M1A-E-0234 — `docs/audit-engine/AE-32C-M7.5.21-Currentness-Gated-Qualification-Replay-Consumer.md`, blob `2b0ec08b60a96d382ce6bff169b2dd937f07b701`, ref `9bd319c3a9942327378735d5f1177d678539ba70`; METADATA_SCREENED_DEFERRED_WITH_TRIGGER → READ_PARTIAL_TARGETED_B3; 6–73, 78–92.
- M1A-E-0239 — `docs/audit-engine/AE-32C-M7.5.26-Cross-Layer-Snapshot-Identity-and-Provenance-Contract.md`, blob `f8d67cc1e1b1474dc133444c2ccf4fdf0f14d57e`, ref `9bd319c3a9942327378735d5f1177d678539ba70`; METADATA_SCREENED_DEFERRED_WITH_TRIGGER → READ_PARTIAL_TARGETED_B3; 6–58.
- M1A-E-0315 — `docs/audit-engine/AE-32C-M7.5.6-Recursive-Provenance-Freshness-Closure.md`, blob `6393fe61cd44983748c4d3bbc1f44a79e3ac68b2`, ref `9bd319c3a9942327378735d5f1177d678539ba70`; READ_PARTIAL → READ_PARTIAL_TARGETED_B3; 10–65, 67–99.
- M1A-E-0317 — `docs/audit-engine/AE-32C-M7.5.7-Provenance-Backed-Assurance-Evaluation.md`, blob `3a08ec16b933258abd7bae98fd3adef47bc110c2`, ref `9bd319c3a9942327378735d5f1177d678539ba70`; METADATA_SCREENED_DEFERRED_WITH_TRIGGER → READ_PARTIAL_TARGETED_B3; 10–94.
- M1A-E-0464 — `docs/audit-engine/AE-46-S1.20-OI-09-R4.3a-Full-Recomputation-Comparison.md`, blob `8ca6242e5583d7f1a4ad3d469041a26634257b51`, ref `9bd319c3a9942327378735d5f1177d678539ba70`; METADATA_SCREENED_DEFERRED_WITH_TRIGGER → READ_PARTIAL_TARGETED_B3; 3–39.
- M1A-E-0505 — `docs/audit-engine/AE-46-S1.21-OI-10-R4c.2c.2-Full-Journal-Checkpoint-Coverage.md`, blob `f94a8d882ac6d18e6ecdba92b43fa8cfe93da52b`, ref `9bd319c3a9942327378735d5f1177d678539ba70`; READ_FOR_INTAKE → READ_PARTIAL_TARGETED_B3; 7–28.
- M1A-E-0628 — `docs/decisions/ADR-047-incremental-reverification-boundary.md`, blob `cc3e3475824f94fc4d8c3de8f7d6f32a050f7a63`, ref `9bd319c3a9942327378735d5f1177d678539ba70`; METADATA_SCREENED_DEFERRED_WITH_TRIGGER → READ_PARTIAL_TARGETED_B3; 7–38.

Five newly targeted metadata-only records and three reopens; 186→191 distinct source IDs with targeted reading, 331→326 metadata-only residuals. The original 1,012 rows and dispositions are untouched; 821 source records have no reading overlay at this depth. This is not a full-text census. The source histories remain bounded and original validation claims are not upgraded.

## 7. Detached finite discriminators and structural verification

Run the companion standalone JavaScript with Node.js. The finite fixture was executed directly in V8 while preparing this packet; it does not import repository engine code. It is not a replay of historical experiments. The independent clean synchronous closure and finite reachability oracles are explicit; the antichain fixture checks membership and projection from direct environment closures, not a production antichain propagator.

| Fixture | Case iterations | Assertions passed |
|---|---:|---:|
| Rule-deletion frontier reset vs clean synchronous rebuild | 8192 | 16384 / 16384 |
| Rule addition reuse vs clean rebuild | 8192 | 16384 / 16384 |
| Exact antichain membership and consistency projection | 2048 | 29096 / 29096 |
| Recursive freshness vs independent reachability oracle on all ordered four-node DAGs | 20736 | 41472 / 41472 |
| Single-token nogood index under fixed inventory | 816 | 816 / 816 |
| Signed SCC stratification criterion, three vertices, ordered nonloop arcs | 729 | 729 / 729 |
| Minimal explicit support growth | 5 | 10 / 10 |
| Shared-root disabling cuts and pruned-cache restoration | 1 | 4 / 4 |
| Witness, multiplicity, replay and historical identity counterexamples | 1 | 6 / 6 |
| Total | 40,720 | 104,901 / 104,901 |

The four-node DAG fixture covers all edges consistent with a fixed vertex order and all local-state assignments in its specified profile, not all cyclic cases. Counts include repeated/overlapping assertions, not independent samples or statistical coverage. The signed-edge fixture has three vertices and nonloop arcs only. No production runtime, CI workflow, native solver or backend was exercised. The written arguments above are scoped mathematical reasoning, not independently certified general proofs.

Structural checks (13): 
- 660 unique provisional pending
- 169 unique canonical pending
- 452 unique historical routes
- 69 prior IDs disjoint from current packet
- selected ID set exact
- 16 source candidate/register blobs match main tree
- all original selected statements and limits preserved
- all selected original route status and canonical/local references resolve
- selected target bodies inspected in canonical or local ledger
- 36 queued 3 deferred
- eight frozen sources exact blobs
- five new metadata-only residuals, not re-counted from B2
- global 577 queued 83 deferred

## 8. Open investigations (not new OI numbers)

- **M1EB3-OPEN-01 — Mixed cycle/invalidation semantics.** E-0315 specifies invalidated dominates unknown in DAG, cycle unknown, but mixed cycle plus reachable invalidation precedence not resolved in source. Reject out-of-profile cycle before returning a positive freshness result; retain invalidation evidence separately pending policy. Trigger: Before use of recursive closure on cyclic or corrupted ledgers; exact reason and status tests. Sources: M1A-E-0315, MDP-X-M1EA-03.
- **M1EB3-OPEN-02 — Planner frontier vs explicit replay.** E-0464 reports hidden-frontier false-CURRENT while explicit replay and fresh result agree. Historical OI-10 negative characterization, not new present-day defect; newer stage1 repair not assessed. Trigger: Before admitting incremental planner coverage; test negative/shortest/optimal/tie frontier, independent actual source/currentness; OI-09/10/12/14 cross-reference. Sources: M1A-E-0464, MDP-G-B06-01.
- **M1EB3-OPEN-03 — Pruned cache and rule/seed changes.** Raw labels and complete rule inventory required or clean rebuild; consistency-only cache cannot restore invalidated/subsumed supports. Seed withdrawal needs extension proof distinct from fixed-seed rule deletion. Trigger: Before any destructive or default maintenance; verify raw closure and exact nogoods. Sources: M1A-M-0061, MF-A-0066, MF-A-0067, MDP-S-B25-19.
- **M1EB3-OPEN-04 — Version binding versus atomic publication.** E-0234 preflight success can be followed by failed replay; E-0239 distinguishes declared identity/replayed source/atomic cross-store; E-0505 bounded journal fixture depends on trusted enrollment/locks/anchor. Equal content/hash is not fresh restored receipt or atomic global state. Trigger: Before production authority or reusing old receipts; validate exact version, fences, source state and trust model; existing OI-09/10/11/12/14. Sources: M1A-E-0234, M1A-E-0239, M1A-E-0505.
- **M1EB3-OPEN-05 — Observation equality vs attempt identity.** G-B01-22 global equal-result wording must identify protected semantic observation separately from attempt/receipt IDs; fresh rebuild and replay intentionally may have distinct identity. Trigger: Before operation contract qualification; specify equality projection and independently validate each receipt. Sources: MDP-G-B01-22, M1A-E-0464, MF-A-0060.

Preserve existing technical-debt/ OI distinctions (OI-09/10/11/12/14); these are research leads, not newly reproduced defects or closure of existing issues. No new numbered OI assigned without current evidence.

## 9. Disposition and next boundary

B3 bounded selection is reconciled; M1e-B and M1 remain open. No canonical promotion, merge, solver admission, engineering changes or authority grant. GROOVE remains suspended, FOL OQ11/HP09-07 deferred under the previous trigger, and QF/S00 and engineering gates unchanged. Next proposed slice **MDP-M1e-B4 — Proof certificates, solver correspondence and epistemically neutral failure**, separating RUP/RAT, proof/checker translation, bounded resource failure and admission; no solver activation. Later decision/authority and quantitative families are still owed.
