# MDP-M1b-B02 — Graph representation, identity and projection

2026-12-12 | M1b IN_PROGRESS. Owner authorized continuation; retention rule unchanged. Eight source records within ten-record batch limit. Source reference 9bd319c3a9942327378735d5f1177d678539ba70 (frozen M1a stage1 manifest, not moving branch head). Read-only live stage1 head at entry d6c9516a20b95d59a6cd0c4260fc66102545285d; no silent substitution of newer records. Main at entry c40dabeb6a2107bad73e426ff70433acecf7ac13. Newer engineering work is preserved and may be added by separate manifest extension. No production, OI, SGFS, S12, QF/S00 or GLB change.

## 1. Method and coverage

Reopened original pinned source records, all listed line ranges visible in this examination; extracted relevant mathematical, structural and ontological questions, not all potential implications. Bales/Johnson review is a repository synthesis, not fresh examination of their paper; Python JSON/RFC 8785/7493, PROV-O and other sources retained as cited, not freshly verified. No web/ScholarGPT search, mathematical proof execution, source code inspection or new CI. Read current MF record bodies/statement and scope fields for relevant IDs (0009,0014–0017,0021–0022,0024,0028,0038,0051–0057,0060–0062,0066,0083,0092,0135,0158,0168–0169), plus heading inventory and B01 ledger. Existing 169 pending candidate count checked. Some related bodies read for comparison but not linked where not needed. Crosswalk only provisional RELATED_TO, no claim proven dependencies, equivalence or final deduplication. No new MF IDs, no promotions. Eight sources are examined for selected intake relevance; other details, cited literature and follow-up documents remain preserved. Frozen manifests untouched.

- **WIKI / M1A-E-0754** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/wiki/Graph_Theoretic_Modeling_of_Large_Scale_Semantic_Networks_Review_and_Impact.md), blob bef0e506c9e22b516464f5cae82a93ba215def12, lines 1–84 of 84 (line-split including terminal blank). Repository review of Bales and Johnson (2006), DOI 10.1016/j.jbi.2005.10.007; not fresh paper examination.
- **GE1 / M1A-E-0096** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/architecture/GE-01_graph_identity_and_domain_integration.md), blob 04765a55c34b9b42a483ab69e7d96685164649ce, lines 1–90 of 90 (line-split including terminal blank). Historical candidate contract; not new acceptance or current source inspection.
- **GE2 / M1A-E-0097** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/architecture/GE-02_persistent_graph_snapshots_and_incremental_updates.md), blob fdc401389b8bbb72d23e838dfc24c3719c1d637a, lines 1–70 of 70 (line-split including terminal blank). Historical persistence and review-only update proposal.
- **CORE / M1A-E-0109** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/architecture/semantic_graph_contract.md), blob 22ef04b79803bdb908b11828ae6858b6525be4f9, lines 1–615 of 615 (line-split including terminal blank). G2.5 draft; vocabulary and preservation requirements, not current normative mathematical selection.
- **SCHEMA / M1A-E-0110** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/architecture/semantic_graph_schema_v1.md), blob 94d05b1471375f581b74a82d371de28d81ffcc7f, lines 1–426 of 426 (line-split including terminal blank). G1.5 draft; original tuple/field names preserved.
- **CODEC / M1A-E-0427** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-S1.20-F2e.2-Identity-Contract-and-Consumer-Ledger.md), blob be4c159fb527048935788377bcaddf3b067ac4cb, lines 1–95 of 95 (line-split including terminal blank). Legacy identity characterization and proposed experimental restricted codec; measured historical reader tranche only.
- **PROJ / M1A-E-0276** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-32C-M7.5.42u-Detached-Typed-Observation-Projection.md), blob f12ac9315b8bdee93b79b3c3f229bab845a4a3ba, lines 1–110 of 110 (line-split including terminal blank). Detached projection source record; recorded CI results, not replayed.
- **CHECK / M1A-E-0278** — [source](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-32C-M7.5.42v-Independent-Projection-Delta-Verifier.md), blob 8f011fb7c44eeb0ac47f480b3f481998411f43cc, lines 1–152 of 152 (line-split including terminal blank). Separate verifier derivation under shared trusted helpers; recorded tests, not independent mathematical proof.

## 2. Local intake records

24 local records, all PENDING, including definitions, propositions, counterexamples, compatibility/representation contracts, ontological questions and deferred research. These are grouped preliminary intake units, not 24 atomic theorems; M2 may split or refine. Own reconstructions clearly distinguished from original contract claims. Existing B01 relationships retained.

### MDP-G-B02-01 — Typed attributed multigraph carrier and sort structure

**Source:** SCHEMA lines 34–50; CORE lines 42–80,86–166. **Type:** Definition / formalization problem. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** SPECIALIZATION_OR_DEFINITION_REVIEW.

**Statement / formalization:** Original schema G=(V,E,R,A,M) and list-backed node/edge records. Proposed formalization question: specify distinct vertex and edge occurrence carriers, endpoint maps s,t:E→V, relation/type maps, attribute and metadata domains, and well-formedness of finite records; include loops/isolates and parallel occurrences explicitly where admitted.

**Limits and remaining qualification:** Source tuple leaves endpoint maps and domains implicit; do not identify lists, sets, occurrences and denoted objects. B01-11 already defines a restricted traversal profile; general carrier still to reconcile.

**Provisional RELATED_TO:** MF-A-0015, MF-A-0016, MF-A-0051, MF-A-0062. B01: MDP-G-B01-11. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-02 — Graph-local identifiers and source/entity denotation

**Source:** CORE lines 86–110; SCHEMA lines 77–85; GE1 lines 14–25,35–45. **Type:** Definition / identity adequacy. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** REUSE_SCOPE_EXTENSION.

**Statement / formalization:** Graph-local unique node IDs and reversible native indices are distinct from entity identity across audits or domains. GE1 proposes canonical UUID/map-key equality, namespaced scientific/audit IDs and opaque source identifiers; source equality and scientific denotation require separate correspondence.

**Limits and remaining qualification:** Original 'same entity' stable-ID aspiration does not prove a unique-name axiom or cross-version identity. Namespace and hash-based bindings require collision handling; exact domain and authority not selected.

**Provisional RELATED_TO:** MF-A-0051, MF-A-0060, MF-A-0062, MF-A-0014. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-03 — Edge content equality versus occurrence identity

**Source:** CORE lines 136–166; SCHEMA lines 130–148; CODEC lines 52–58. **Type:** Formalization / ambiguity. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** RELATED_SCOPE_CONFLICT.

**Statement / formalization:** Early draft identifies edge by source,target,relation plus optional payload; later codec explicitly separates content and occurrence identity. Candidate resolution: a content map from occurrences to typed rows may be noninjective, so identical content can represent distinct occurrence tokens.

**Limits and remaining qualification:** Retain original phrasing and later distinction, do not edit old draft. Need exact multiplicity, ordering and history semantics; no inference that payload hash is unique or that no duplicates exist.

**Provisional RELATED_TO:** MF-A-0016, MF-A-0021, MF-A-0051, MF-A-0062. B01: MDP-G-B01-02, MDP-G-B01-10, MDP-G-B01-17. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-04 — Attributes, metadata and provenance roles

**Source:** CORE lines 170–241; SCHEMA lines 221–294. **Type:** Definition / ontological design question. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** DEFINITION_REVIEW.

**Statement / formalization:** Source distinguishes descriptions of represented objects/relations from record, extraction and processing context. Formalization question: declare separate field roles and provenance relations (entity/activity/agent, source span, extraction, time, transformations, uncertainty).

**Limits and remaining qualification:** Not a theorem that every field has one universal role; examples include confidence in attributes and uncertainty in provenance. No PROV-O adoption or confidence calculus. Preserve alternatives and source terminology.

**Provisional RELATED_TO:** MF-A-0014, MF-A-0024, MF-A-0062. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-05 — Versioned schema fields and explicit decoding

**Source:** CORE lines 245–292,573–592; SCHEMA lines 55–75,295–312,356–363. **Type:** Formalization / migration question. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** REUSE_SCOPE_EXTENSION.

**Statement / formalization:** G1.5 node serialized 'kind' differs from G2.5 'type'; in-memory node_id/entity_type and source_id/target_id/relation_type map to serialized id/type and source/target/relation. Need versioned admissible grammars and exact encode/decode/migration contracts.

**Limits and remaining qualification:** Not a claim runtime currently accepts either spelling, nor a defect diagnosis. Preserve both drafts; compare exact reader/versions in later applicability. Existing MF-A-0062 covers version-bound roundtrip; MF-A-0053 constraint compatibility.

**Provisional RELATED_TO:** MF-A-0053, MF-A-0062, MF-A-0016. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-06 — Lossless or operation-relative backend projection

**Source:** CORE lines 296–421; SCHEMA lines 313–355. **Type:** Correspondence hypothesis. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** REUSE_SCOPE_EXTENSION.

**Statement / formalization:** For declared representation map p:X→Y, a reversible mapping of node IDs is necessary for exact node recovery on its image but insufficient for recovering relation types, occurrences, attributes, metadata or semantic meaning. Require exact side data or declared losses and operation-specific observation factorization.

**Limits and remaining qualification:** Different supported profiles may preserve different results. Source draft lists fields and loss reporting; does not prove full injectivity or arbitrary native operation correctness. Compare B01-02/17 and SGFS portfolio later.

**Provisional RELATED_TO:** MF-A-0009, MF-A-0015, MF-A-0016, MF-A-0060, MF-A-0062. B01: MDP-G-B01-02, MDP-G-B01-17. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-07 — Numerical and RDF representations need separate loss contracts

**Source:** CORE lines 357–386,401–421; SCHEMA lines 130–148. **Type:** Formalization / lossy-projection question. **Disposition:** PENDING; DEFERRED_WITH_REASON. **Intake route:** DEFERRED_WITH_REASON.

**Statement / formalization:** Source proposes matrix/sparse representation and reversible node-index mapping; RDF resource/predicate/object mapping is optional. Investigate when a declared matrix/triple projection retains binary support but loses parallel occurrence payload, multiplicity, context or isolated entities.

**Limits and remaining qualification:** Source does not define a concrete aggregation policy; no universal assertion all matrix/RDF encodings lose information. Exact side mapping and typed interpretation can preserve more; retain deferred RDF/OWL and numerical alternatives.

**Provisional RELATED_TO:** MF-A-0009, MF-A-0016, MF-A-0017, MF-A-0021, MF-A-0051, MF-A-0060. B01: MDP-G-B01-02. No proven duplication or dependency.

**Reactivation:** When source screening, required mathematical dependency, or explicitly selected application demands this profile; retain exact source and reason.

### MDP-G-B02-08 — Graph content, interpretation context and authority are distinct

**Source:** WIKI lines 7–40,52–53,82–83; CORE lines 38,447–465,596–614; SCHEMA lines 11,215–219,336–355. **Type:** Formalization / epistemic boundary. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** RELATED_SCOPE_CONFLICT.

**Statement / formalization:** Earlier drafts call canonical graph a source of truth for representation; wiki distinguishes graph-content fingerprint from semantic interpretation context and topology from ontology/policy. Candidate observation depends on declared graph and interpretation contract; graph equality alone does not determine truth, meaning or authority.

**Limits and remaining qualification:** Do not conflate internal canonical representation with external truth. Same graph bytes can be interpreted under distinct relation meanings; validate actual source/context and obligation before findings. Not a general philosophical theorem.

**Provisional RELATED_TO:** MF-A-0009, MF-A-0014, MF-A-0038, MF-A-0054, MF-A-0060, MF-A-0062. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-09 — Topological measurements are not normative or semantic judgments

**Source:** WIKI lines 42–50,69–80. **Type:** Counterexample / research question. **Disposition:** PENDING; DEFERRED_WITH_REASON. **Intake route:** DEFERRED_WITH_REASON.

**Statement / formalization:** Retain source's negative distinctions: centrality not scientific importance, high degree not correctness, shortest structural path not necessarily executable program path, clustering not semantic validity. Proposed qualification requires specifying metric, semantic target and model/correspondence; baseline shifts are review leads rather than violations.

**Limits and remaining qualification:** No mathematical metric/threshold or behavioral model given in source. No proof that healthy graphs are scale-free/small-world. Preserve centrality, clustering, motifs, hubs and longitudinal topology research deferred, not discarded.

**Provisional RELATED_TO:** MF-A-0009, MF-A-0022, MF-A-0038, MF-A-0054, MF-A-0060. B01: MDP-G-B01-12. No proven duplication or dependency.

**Reactivation:** When source screening, required mathematical dependency, or explicitly selected application demands this profile; retain exact source and reason.

### MDP-G-B02-10 — Structural change and review-only dependency reach

**Source:** WIKI lines 55–67; GE2 lines 22–27,54–59. **Type:** Formalization / application hypothesis. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** RELATED_CORRESPONDENCE.

**Statement / formalization:** Compare pinned graph snapshots by entity, typed relation, component, reachability, neighborhood, degree and context changes. GE2 uses bounded reverse traversal of declared dependency relation to propose review candidates; generic SCIENTIFIC_RELATION does not entail directional dependency.

**Limits and remaining qualification:** Delta definitions and completeness conditional on identity, vocabulary, exact projection and caps. Structural reachability not causal inference, entailment or edit authority. No automatic findings; preserve all proposed topology-delta measures.

**Provisional RELATED_TO:** MF-A-0051, MF-A-0052, MF-A-0060, MF-A-0066. B01: MDP-G-B01-07, MDP-G-B01-08, MDP-G-B01-10, MDP-G-B01-22. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-11 — Tagged disjoint union of domain views

**Source:** GE1 lines 14–47. **Type:** Definition / correspondence hypothesis. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** SPECIALIZATION_REVIEW.

**Statement / formalization:** GE1 maps scientific and audit records through domain tags and rejects collisions instead of silently merging names. Candidate formalization: disjoint union of tagged admitted IDs, exact source record correspondence and referential integrity; cross-domain relation assertion retains unverified original type as attribute.

**Limits and remaining qualification:** Tagging can distinguish domains but does not prove injectivity within a domain, hash uniqueness, identity of denotations, or fact truth. Reversible mapping only under exact ID grammar; preserve CITES_STRUCTURALLY vs PROVES/SUPPORTED_BY distinction.

**Provisional RELATED_TO:** MF-A-0014, MF-A-0015, MF-A-0016, MF-A-0038, MF-A-0051, MF-A-0062. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-12 — Detached projection and immutable input frame

**Source:** GE1 lines 35–47; GE2 lines 12–30,61–68; PROJ lines 47–58. **Type:** Correspondence / transition contract. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** RELATED_CORRESPONDENCE.

**Statement / formalization:** A projection can return new graph records while preserving all admitted original input records and refusing conflicting identity/dangling references. Formalize equality of typed records, ownership/alias scope, input frame and failure outcome; observable nonmutation is distinct from mathematical output equality.

**Limits and remaining qualification:** Source claims deep copies or independent verification in particular designs; no general proof against mutation, aliases, exceptions or concurrency. Compare B01 integrity and MF DPO frame without pretending these are DPO rewrites.

**Provisional RELATED_TO:** MF-A-0060, MF-A-0062, MF-A-0135, MF-A-0158. B01: MDP-G-B01-18, MDP-G-B01-23. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-13 — Persistent snapshots, reproducibility and atomic publication

**Source:** GE2 lines 15–30,61–69; CODEC lines 43–50,80. **Type:** Formalization / deferred research. **Disposition:** PENDING; DEFERRED_WITH_REASON. **Intake route:** DEFERRED_WITH_REASON.

**Statement / formalization:** Model append-only content-addressed objects, commits, transitions and selected HEAD; candidate read check reconstructs chain and deltas, validates canonical bytes/hashes. Repeated identical inputs claimed idempotent, updates use expected-HEAD CAS and atomic publication after objects synced.

**Limits and remaining qualification:** Need exact transaction/crash/concurrency model and reference equivalence. Structural persistence is not proof of linearizability, atomic durability, arbitrary history or trusted origin. Stale lock refusal retained; advanced concurrency and publication deferred.

**Provisional RELATED_TO:** MF-A-0062, MF-A-0066, MF-A-0135, MF-A-0168. B01: MDP-G-B01-22, MDP-G-B01-23. No proven duplication or dependency.

**Reactivation:** When source screening, required mathematical dependency, or explicitly selected application demands this profile; retain exact source and reason.

### MDP-G-B02-14 — Self-consistent digests do not prove source authenticity or expected content

**Source:** GE2 lines 28–30; GE1 lines 24–25,46–47; CODEC lines 47–49,58,80; CHECK lines 79–92. **Type:** Counterexample / security correspondence. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** RELATED_CORRESPONDENCE.

**Statement / formalization:** Original contracts distinguish digest checks from trusted origin, and report rehashed inconsistent record refusal. Formalization: if verifier's only reference is a replaceable store and replaceable root, a substituted internally consistent history may satisfy internal consistency predicates; external anchor/source correspondence needed for intended identity.

**Limits and remaining qualification:** Not cryptographic attack construction, not claim all authenticated stores forgeable. State trust model; exact comparison to independent expected records differs from recomputed receipt digest. Historical one-generation fixture not arbitrary history evidence.

**Provisional RELATED_TO:** MF-A-0009, MF-A-0014, MF-A-0038, MF-A-0062, MF-A-0135, MF-A-0168. B01: MDP-G-B01-15, MDP-G-B01-19. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-15 — Order invariance, multiplicity and preimage equality in legacy codec

**Source:** CODEC lines 52–58. **Type:** Definition / compatibility obligation. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** SPECIALIZATION_REVIEW.

**Statement / formalization:** Legacy graph fingerprint sorts complete serialized records; input collection permutation need not change preimage, while repeated records remain in the sorted list. Distinguish exact preimage equality, content digest equality, isomorphism, semantic context and occurrence identity.

**Limits and remaining qualification:** Restrict to admitted stable encodable records and exact legacy JSON behavior (including allow_nan, nonnormalized Unicode and shallow alias caveats). Sorting is not atomic snapshot capture. Actual producer/reader compatibility later; no hash-injectivity claim.

**Provisional RELATED_TO:** MF-A-0009, MF-A-0060, MF-A-0062. B01: MDP-G-B01-17, MDP-G-B01-21. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-16 — Truncated digest birthday approximation

**Source:** CODEC lines 58. **Type:** Proposition candidate / probability model. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** POTENTIALLY_DISTINCT_PROBABILITY.

**Statement / formalization:** Source: width w in hex digits corresponds to b=4w bits (24/28/32→96/112/128); for n distinct inputs under ideal independent uniform b-bit outputs, approximate collision probability n(n−1)/(2·2^b) when small. Proposed M2 task: specify probability space, exact event (at least one collision), derive exact finite expression and approximation error/domain.

**Limits and remaining qualification:** Not actual SHA-256 security proof, no estimate for encoding collisions, adversarial or nonindependent inputs, mutable state or malformed payload. Distinct preimages may share digest; never use approximation as exact equality check. New derivation not performed.

**Provisional RELATED_TO:** MF-A-0009, MF-A-0062. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-17 — Restricted typed canonical preimage grammar

**Source:** CODEC lines 60–68. **Type:** Definition / conjecture. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** POTENTIALLY_DISTINCT_CODEC.

**Statement / formalization:** Experimental profile: null, Boolean, Unicode scalar strings subject to chosen restricted I-JSON constraints, safe-range exact integers, ordered arrays, unique string-key objects; reject floats, unsupported types, cyclic inputs, invalid keys and unsupported strings. Canonical encoding with UTF-16 key order, UTF-8 bytes, explicit frame/version/domain separation. Candidate injectivity: equal admitted values iff equal canonical preimages under specified typed equality and grammar.

**Limits and remaining qualification:** No full RFC 8785 conformance; specify noncharacters, escaping, duplicate-key check before collapse, bounds, exact frame, independent vectors; Boolean distinct from integer. Injectivity of serialization not digest injectivity. No production migration or solver selection.

**Provisional RELATED_TO:** MF-A-0009, MF-A-0055, MF-A-0062. B01: MDP-G-B01-21. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-18 — Namespace, version and consumer bindings

**Source:** CODEC lines 11,41–68,78–80,94. **Type:** Formalization / reader correspondence. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** RELATED_CORRESPONDENCE.

**Statement / formalization:** Separate content, occurrence, semantic context, effective request, execution and publication identities. Same namespace/width does not imply same preimage fields; legacy reader and versioned experimental reader require explicit binding/migration. Source counts direct literal uses, not all dynamic callers.

**Limits and remaining qualification:** Exact producer/reader pair, version, unsupported refusal, field/qualified-name/alias/monkeypatch behavior, store bytes and external consumers require separate evidence. Historical census not mathematical proof of closure. No in-place rehash migration.

**Provisional RELATED_TO:** MF-A-0060, MF-A-0062, MF-A-0135. B01: MDP-G-B01-15. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-19 — Typed observation projection without truth promotion

**Source:** PROJ lines 17–45; CHECK lines 43–60,94–106. **Type:** Definition / ontology and mapping contract. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** REUSE_SCOPE_EXTENSION.

**Statement / formalization:** Projection's admitted observation types, typed record nodes, occurrence/candidate/outcome/obligation/gap relations and explicit allowlist preserve distinction between structurally observed records and semantic acceptance. No fabricated file node, no SUPPORTS/PROVES/VERIFIED_BY/SATISFIES/ACCEPTED_AS_EVIDENCE promotion.

**Limits and remaining qualification:** Source versioned policy, not universal ontology or theorem. Coverage denominator and obligation binding preserved; record types and relations are candidate ontology/structural vocabulary for future A2. Retain all original categories and exact allowed/prohibited lists in source.

**Provisional RELATED_TO:** MF-A-0014, MF-A-0024, MF-A-0028, MF-A-0038, MF-A-0052, MF-A-0054. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-20 — Exact detached delta by compatible typed record union

**Source:** PROJ lines 43–58; CHECK lines 62–77. **Type:** Proposition / certificate formalization. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** POTENTIALLY_DISTINCT_CERTIFICATE.

**Statement / formalization:** Candidate reconstruction: base and independently required contribution are finite typed ID→row maps per sort; admit common keys only with identical rows, validate unique keys and endpoints. Expected output is compatible union; new keys exactly contribution keys minus base keys, base rows unchanged. Equality of whole output to expected union equivalent to frame and exact-addition checks, under this map grammar.

**Limits and remaining qualification:** Explicit edge identity/multiplicity profile essential; do not collapse multigraph parallel occurrences or duplicate raw keys before validation. Source's independent comparison is not a DPO theorem; derivation of desired contribution, canonicalizer and actual graph correspondence separate. Proof qualification pending.

**Provisional RELATED_TO:** MF-A-0015, MF-A-0016, MF-A-0062, MF-A-0135, MF-A-0158. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-21 — Idempotent compatible replay versus identity conflict

**Source:** PROJ lines 43–58; CHECK lines 75–77. **Type:** Proposition / operational distinction. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** POTENTIALLY_DISTINCT_REPLAY.

**Statement / formalization:** Within fixed finite typed maps and fixed compatible contribution C, applying compatible union with C twice gives the same row map as once. Reused matching keys need not count as new additions; same key/different content is inadmissible. Source claims exact generated-node replay idempotent.

**Limits and remaining qualification:** Algebraic map-level candidate reconstruction, not replay across changed source/receipt/context or an actual claim entire operation including receipt remains identical after changing base. Check edge occurrence and receipt policy; no historical reuse authority.

**Provisional RELATED_TO:** MF-A-0060, MF-A-0062, MF-A-0135, MF-A-0168. B01: MDP-G-B01-10. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-22 — Independent expected graph versus producer receipt

**Source:** CHECK lines 11–17,19–60,79–108. **Type:** Formalization / negative evidence boundary. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** RELATED_CORRESPONDENCE.

**Statement / formalization:** Separate source-admission verification, independent desired-delta derivation, exact graph comparison and receipt verification. Counts/digest agreement alone cannot establish expected graph; correct graph plus wrong receipt must also fail specified acceptance.

**Limits and remaining qualification:** Producer/checker may share source envelope verification, canonical serialization and policy constants. Separate derivation is not independent proof of these common assumptions or source completeness. Preserve adversarial examples (extra/missing rows, equal counts wrong graph, malformed identity, authority promotion).

**Provisional RELATED_TO:** MF-A-0009, MF-A-0014, MF-A-0038, MF-A-0062, MF-A-0135. B01: MDP-G-B01-15. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-23 — Derived graph content does not inherit authoritative snapshot identity

**Source:** PROJ lines 39–45,60–68,89–107; CHECK lines 17,94–106,145–151. **Type:** Formalization / versioned binding. **Disposition:** PENDING; QUEUED_FOR_M1E_M2. **Intake route:** RELATED_CORRESPONDENCE.

**Statement / formalization:** Original receipt binds base snapshot and resulting graph-content digest separately; derived projection is not a newly captured snapshot under legacy v1. Snapshot v2 and ledger rebinding separate contracts; preserved coverage denominator/obligation identity is not expanded evidence coverage or semantic approval.

**Limits and remaining qualification:** No automatic snapshot rebinding, publication, rule satisfaction or integration. Future proof requires exact state/version, coverage and consumer authority correspondence; not activated here.

**Provisional RELATED_TO:** MF-A-0014, MF-A-0024, MF-A-0038, MF-A-0053, MF-A-0062, MF-A-0135. B01: MDP-G-B01-10, MDP-G-B01-15. No proven duplication or dependency.

**Reactivation:** During M1e reconciliation and selected M2 qualification.

### MDP-G-B02-24 — Representation mutation, synchronization and domain-independent operation

**Source:** CORE lines 425–465,515–539; SCHEMA lines 313–363; GE2 lines 54–59. **Type:** Formalization / deferred research. **Disposition:** PENDING; DEFERRED_WITH_REASON. **Intake route:** DEFERRED_WITH_REASON.

**Statement / formalization:** Backend projection is derived state; source requires explicit canonical modification/synchronization and producer-neutral admission. Retain unresolved graph-level metadata, domain vocabulary, ordering, formal provenance, roundtrip, loss reporting, LLM uncertainty and future document-section feedback.

**Limits and remaining qualification:** Historical architectural preferences, not proof canonical mutation semantics correct or global universal representation exists. Defer formal synchronization/authority and domain-specific application to later packages, preserving old draft and unresolved requirements.

**Provisional RELATED_TO:** MF-A-0053, MF-A-0055, MF-A-0060, MF-A-0062, MF-A-0135, MF-A-0169. B01: MDP-G-B01-18, MDP-G-B01-23. No proven duplication or dependency.

**Reactivation:** When source screening, required mathematical dependency, or explicitly selected application demands this profile; retain exact source and reason.


## 3. Reconciliation findings, not corrections to source documents

1. **Carrier and grammar:** G1.5 draft G=(V,E,R,A,M) and G2.5 list-backed model need explicit endpoint maps, sort/occurrence and equality definitions. G1.5 'kind' and G2.5 'type' differ on paper. This is a versioned formalization/compatibility question, not evidence of live parser failure. G2.5 'canonical edge identity' uses endpoints/relation plus optional payload, F2e.2 explicitly distinguishes content and occurrence. Keep historical text, not impose one silently.
2. **Representation/meaning/authority:** early canonical 'source of truth' language is scoped to internal representation; later wiki and projection docs explicitly reject inference of normative truth from topology. Preserve original language, distinguish content, semantic interpretation, source truth, actual execution and authorization. The old universal-carrier aspiration is not a mathematical theorem or a reason to overturn R6-SG's operation-relative portfolio.
3. **Reversible indices vs exact observation:** bijective vertex-index correspondence alone cannot certify occurrence-, attribute-, relation- or provenance-sensitive operations. MF-A-0009/0060 are abstract relation routes, MF-A-0015/0016 restricted encoding results; no proof of actual adapter correspondence. Declared loss can be acceptable for chosen operation. Do not rank libraries.
4. **Canonical bytes vs cryptographic digest:** F2e.2 distinguishes encoding equivalences and ideal-model birthday probability. Retain source approximate formula with its assumptions; M2/M4 must define distinct input/preimage, probability space, event and error bounds, not convert hash collision resistance into mathematical injectivity. Restricted codec proposal rejects floats and has explicit grammar; no silent RFC conformance or legacy migration. Same namespace/width does not establish same preimage or authority.
5. **Map-union reconstruction vs actual projection:** projection verifier source supplies exact-frame and expected-addition requirements, giving candidate finite-map union characterization. Admitted unique IDs and complete typed row identity required; raw duplicates cannot be hidden by map normalization. Idempotence is for fixed compatible contribution at map level, not every full replay receipt. Both derivation and shared trusted helpers require later assurance; report count agreement insufficient.
6. **Evolution and persistence:** preserve source GE2 idempotence/atomicity claims as scoped contract obligations, not proof of arbitrary concurrent/crash behavior. B01-19–23 already retain exact detection, rebuild and journal questions. New intake references them without replacing or prematurely merging. Structural dependency review is not causal or normative inference.

## 4. Historical evidence and explicit deferrals

F2e.2 §7 records run 47019561205, 744 targeted and 53 independent, 205 historical candidates/58 direct imports, 25 modules/41 literal sites/36 namespaces and one generation-one store fixture with two rehashed inconsistent controls. Full regression not requested; dynamic/external closure not established. All original archive hashes and measurements remain source-reported evidence, not freshly downloaded/replayed. M7.5.42u reports initial failure 46346151556 due to redundant path field and corrected 12-test run 46356820816; M7.5.42v reports 29 verifier tests, 41 combined, run 46354416743, earlier test-harness identity comparison error corrected; separately recorded v2 and opt-in consumer tranches do not imply default activation. No mathematical theorem established by test counts.

Retain and defer exact numerical/RDF mapping, PROV ontology, graph topology metrics/scale-free/small-world interpretation, advanced persistent/concurrent stores, authenticated histories, portable codecs, synchronization and domain scientific/LLM uncertainty, broader reader/producer closure, source proof/edition and actual adapter/consumer correspondence. Their activation requires selected mathematical dependency, targeted source screening or justified application. Nothing is deleted, including historical draft differences, rejected hypotheses or older acceptance evidence. The source contracts also contain extensive example vocabularies, implementation and workflow details; these remain linked, not declared irrelevant. No new external bibliography search in consolidation.

## 5. Status and next step

B02 records 24 local intake groups; B01 23, cumulative 47 (not independent or deduplicated atomic mathematics). B02 22 distinct provisional existing MF links. Eight additional distinct frozen source-record IDs; eleven cumulatively across B01/B02, with B01 two long records still partially examined. Eight B02 documents screened at content level, not a claim every possible mathematical statement extracted. B01 and source manifest remain unchanged. No item discarded or canonical ID assigned. [Machine-readable ledger](M1b-B02-graph-items.json) includes source lineages, statuses, scopes and reactivation conditions. M1b remains open; next finite graph batch recommended on graph evolution/delta, invalidation and operation-specific completeness, or other unexamined high-relevance source families. M1c GLB and M1d semantic reconciliation subsequently, M1e cross-stream deduplication. No independent proof or production work. Stop this batch after verified publication.
