# Supplemental research examination — Semantic Knowledge Graph (Grainger et al., 2016)

**Date:** 2026-12-09 | **Pass:** 1 (full article, mathematical reconstruction, bounded reference checks and transfer triage) | **Local disposition:** ACCEPTED_WITHIN_SCOPE as a supplemental research examination; repository integration PENDING; all new mathematical candidates PENDING independent qualification; engineering admission NONE.

**Proposed principal destination:** S06 — Emergence and discovery of semantic relationships. This is not formal closure of S06, a replacement of its R5 core sources, or approval of a new production subsystem. S05 completion, current S06 reading caps, exact register IDs and existing overlap must be reconciled against the repository before integration. No GitHub operation performed in this pass at owner's request. No source register, MF register, production OI, code, CI or workflow changes. All provisional identifiers below are paper-local keys, not allocated repository identifiers.

## 0. Source and evidence manifest

- **Local source key:** SKG16. Trey Grainger, Khalifeh AlJadda, Mohammed Korayem, Andries Smith, *The Semantic Knowledge Graph: A compact, auto-generated model for real-time traversal and ranking of any relationship within a domain*. Exact user-supplied PDF `1609.00464v2.pdf`, arXiv:1609.00464v2 [cs.IR], 5 September 2016, 10 PDF pages, SHA-256 `0138398fe404c0c6c23ebf2059a22737842b8485e2d980f097596ee7813230c9`. Bibliographic publication: IEEE DSAA 2016, pp. 420–429, DOI [10.1109/DSAA.2016.51](https://doi.org/10.1109/DSAA.2016.51). [arXiv record](https://arxiv.org/abs/1609.00464); [DBLP conference record](https://dblp.org/rec/conf/dsaa/GraingerAKS16); [author presentation record](https://www.treygrainger.com/posts/presentations/the-semantic-knowledge-graph/). The arXiv abstract and bibliographic search results corroborate identity; publisher PDF not collated. The local PDF is the authoritative version for this examination. All page references below are **1-based local PDF page numbers**, not conference page numbers.
- **ScholarGPT:** exact arXiv v2 lookup and fallback OpenAlex keyword search (`Semantic Knowledge Graph Grainger AlJadda`, 5 requested) both returned internal service errors on 2026-12-09. No ScholarGPT metadata, counts, citations or abstracts claimed from those attempts. The requested LS2/4/5/8/9 critical reading methods were applied directly to the supplied PDF. Public web search was used only for bibliographic corroboration; versioned arXiv PDF retrieval failed, so no remote screenshot or byte collation. Local PDF text extracted with `pdftotext -layout`; visual readings of figures 2/3/5 and Tables I/II/IV from the uploaded render, and direct rendered checks of pp. 4 and 8 for formula ambiguities. All seven sections and references reviewed, not all cited works independently examined.
- **Reference implementation:** the paper links [careerbuilder/semantic-knowledge-graph, branch dsaa2016](https://github.com/careerbuilder/semantic-knowledge-graph/tree/dsaa2016), p. 1 fn. 1. Source code, configuration, exact commit, dependency versions, license, test datasets and performance have **not** been inspected or reproduced. This URL is source-reported, not a fresh code verification.
- **Scope:** one article, one finite set-theoretic reference profile, 10 named discriminators plus exhaustive four-document configurations. No additional mandatory literature unit. Distinguish **source observation**, **our reconstruction**, **candidate architectural transfer**, **counterexample** and **deferred research** throughout. No assertion of original mathematical discovery or independently qualified theorem.

## 1. Executive synthesis and disposition

The paper replaces eager pairwise relationship materialization with an implicit term/field–document incidence carrier. A query determines a document extent; intersecting extents gives a witness set for a relationship; reverse lookup discovers candidate destination terms; a scoring function ranks them relative to a foreground/background. This makes the paper especially relevant to a discovery layer in which candidate structures can emerge from corpus evidence. The paper's demonstrated relation is **indexed co-occurrence and association**, not logical implication, causal explanation, identity or semantic truth. It is best treated as an optional research mechanism for finding candidates, not as a universal replacement for typed graph facts, grouped inference, provenance or belief maintenance.

**Selected transfer:** retain typed, source-linked query expressions and exact witness-set operations as a bounded discovery candidate. Admit discovered associations as hypotheses only. Use the shared graph carrier where appropriate; keep retrieval and scoring behind a declared semantic contract and an independent admission/checking boundary. No decision to install Solr/Lucene, implement this paper, add a graph backend, create a separate engine or introduce numerical epistemic policy.

**Important findings:** (i) undirected witness incidence does not imply symmetric z-score or directional confidence; (ii) pairwise walks, and even pairwise-complete cliques, need not possess a joint document witness; (iii) current extent equality is neither expression identity nor stable update equivalence; (iv) the printed scoring formulas need domain and indexing qualification; (v) pruning and score thresholds cannot establish absence of meaningful relations; (vi) the source's experimental evidence supports a narrow conditional quality estimate, not general accuracy or truth.

## 2. LS5 — Structure mapping: source organization and argument

| Source locator | Source contribution | Transfer / limitation |
|---|---|---|
| Abstract, I, pp.1–2 | Automatic corpus-derived graph with dynamic nodes/edges; critiques prior explicit graph construction | Motivation for lazy hypothesis discovery; not a proof that all other KG/ontology systems lack contextual relations |
| II, p.2 | Existing ontologies and ontology learning; loss of textual nuance | Context for S04; do not infer an exhaustive comparison or dismiss formal ontologies |
| III.A–B, p.3, Fig.1 | Hierarchy from corpus to document, field, term sequence, term, characters; tagged entities; undirected incidence graph | Separate source occurrence, field, term, query expression, extent and semantic object; explicit position semantics |
| III.C, p.4; Fig.2 p.5 | Bidirectional indexes; dynamic edge and compound node materialization | Exact witness-set and query-expression contract |
| III.D–E, pp.4–5 | Foreground/background z-score, recursive traversal, score or count ranking, top-m/threshold | Score scope, invalid denominator, directional edge weights and completeness conditions |
| IV, pp.5–6, Figs.2–3, Tables I–II | Lucene/Solr plugin; REST query API, typed fields and nested traversal | Research adapter pattern; no backend adoption or current performance claim |
| V.A, pp.6–7, Table III | Blacklisting low-relatedness pairs on job-posting corpus | Conditional precision of blacklist sample, incomplete error accounting |
| V.B, pp.7–8, Figs.4–5 | Consequent/antecedent scoring for career paths and query expansion | Directional association with temporal scope; not prediction validation or logical abduction |
| V.C, pp.8–9, Table IV | Ranking entities in a new document using a topic query | Candidate retrieval/ranking for scientific and code documents; not faithful semantic summarization proof |
| VI, pp.9–10 | Proposed semantic search, custom scores, document filtering, trends, recommendations, root-cause/abuse detection | Future work, not demonstrated capabilities |
| VII, p.10 | Compact implicit graph and top-ranked traversal claims | Complexity depends on actual posting sets, candidate branching and ranking; no universal performance or completeness guarantee |

Figure 1 establishes the source's textual hierarchy. Figure 2(a) depicts field-specific reverse and forward indexes; 2(b) depicts shared-document edges, while 2(c) depicts query-materialized compound nodes. Figure 3(c) separates implementation data structure, set-theoretic witness representation and graph projection; this supports the project's existing distinction between graph carrier and semantic interpretation. Figure 3(b) shows multiple levels of scored traversal. Figure 5 supplies an antecedent-scoring example but does not resolve the printed denominator inconsistency. Table II illustrates nested request/response counts, not a reproducible benchmark; the explicit `java` destination can appear in addition to discovered values, so do not infer universal result cardinality from `limit:3` alone. Table IV gives a ranked set of phrases (e.g., data engineer 0.96 and hadoop 0.8) rather than a proposition-preserving document summary.

### 2.1. Proposed responsibility map (not implemented)

```mermaid
flowchart TD
    A[Versioned sources and occurrences] --> B[Typed indexing and analyzer profile]
    B --> C[Query expression and context]
    C --> D[Exact document witness sets]
    D --> E[Candidate relationship discovery]
    D --> F[Independent witness checker]
    E --> G[Scoped ranking and bounded exploration]
    G --> H[Hypothesis record with provenance]
    F --> H
    H --> I[Independent semantic and domain validation]
    I --> J[Authorized admission or HOLD]
```

Index witnesses certify only an indexed relationship under a fixed profile. They are not automatically evidence that the proposition expressed in a source is true. Consumer authority remains external to retrieval and ranking. Preserve the possibility of negative evidence, disagreement, missing support and hypothesis suspension from B1/B2/B3.

## 3. LS4 — Key concept clarity and mathematical reconstruction

### 3.1. Incidence carrier and projection (III.B–C)

**Source:** an undirected graph with nodes representing items tagged by entity type, and edge values representing the documents shared by two tagged items. The paper distinguishes inverted (term→documents/positions) and uninverted (documents→terms) indexes. Its set notation for documents is informal (p.3 uses `di={x|x∈X}` without an occurrence restriction); interpret it as the items actually occurring in document i, not every item in the vocabulary. Tags and field restrictions must be honored in both lookup directions.

**Reconstruction:** let D be a finite, versioned set of document identities; V be a finite inventory of tagged terms for the fixed atomic index. Let I ⊆ V×D denote the indexed incidence relation. Let P(v)={d∈D:(v,d)∈I}, Q(d)={v∈V:(v,d)∈I}. Then d∈P(v) iff v∈Q(d) provided both indexes correspond to the same complete snapshot and field/analyzer contract. These are two views of the same incidence, not independent sources of corroborating evidence.

For background B⊆D, define W_B(u,v)=B∩P(u)∩P(v). The undirected co-occurrence projection has an edge for distinct u,v iff W_B(u,v)≠∅. Define the popularity count as |W_B|. Symmetry follows from commutativity of intersection; the count is bounded by each participating extent. A matrix representation with binary incidence M (term rows, document columns) yields (M Mᵀ)uv=|P(u)∩P(v)|; this counts documents, not token frequencies or independent evidence. The diagonal is |P(u)|; self-loops depend on explicit convention. Dense projected graphs may be generated from sparse carrier data. For d containing k distinct indexed nodes, it may witness up to k(k−1)/2 distinct unordered pairs; aggregate duplicate pairs deduplicate. Thus avoiding eager materialization can save storage, but not necessarily reduce total worst-case output work.

A document can be represented as a hyperedge connecting its indexed items; the pairwise projection is its clique expansion. This is a mathematical interpretation of the source, not an explicit hypergraph implementation claimed in the paper. The document identity and item occurrence information must survive projection if joint witness queries are expected. Related existing MF: grouped inference carrier MF-A-0008/0015/0019; their actual source correspondence remains pending.

### 3.2. Query-composed nodes and identity (III.C, Fig.2)

The source permits compound entities representable by document sets, including textual phrases and combinations. **Candidate reconstruction** for Boolean queries with an explicit document universe B:

- E_B(a AND b)=E_B(a)∩E_B(b)
- E_B(a OR b)=E_B(a)∪E_B(b)
- E_B(NOT a)=B\E_B(a) (retrieval complement only, not classical negation of an asserted proposition)

A positional phrase query needs positional occurrence and field data, not merely the intersection of postings for its words. W07 verifies that document-level AND cannot distinguish `a b` from `b a`. Cross-field matches, token normalization, stemming, stopword removal and extraction may also be lossy. “Lossless” can be defensibly interpreted only relative to a declared query fragment and an index-sufficient representation. No general reconstruction of original text, meaning, punctuation, syntax, code scope or scientific formulas follows. Store raw sources and interpretation provenance separately.

Define snapshot-local extensional equivalence q≡σq′ iff their document extents agree under profile σ. This is an equivalence relation and a congruence for the set-valued Boolean operations within the same σ. It need not preserve phrase structure, author intent, truth, source occurrence, independent support or future snapshot behavior. W06 shows identical current extents diverging after a document addition. Keep expression identity and extent identity as distinct lanes; cache reuse only for explicitly extensional operations with the same snapshot, background and profile. Reuse MF-A-0004/0009/0055/0060/0061/0062 rather than duplicate their general statements.

### 3.3. Path semantics and contextual refinement (III.D; Fig.3)

The paper conditions a score on the traversed path. Its printed recursive expression reuses n for both path size and foreground count and supplies confusing index ranges and arguments to g. For a nonempty query-node sequence (v₁,…,vₗ), a precise reconstruction is F₀=B, Fᵢ=Fᵢ₋₁∩P(vᵢ) and W=Fₗ. To score extension v, use foreground Fₗ and y=|Fₗ∩P(v)|. The reconstruction implements the intended conjunctive path conditioning, not a claim of source-code equivalence. Fᵢ is nested and |Fᵢ| nonincreasing. Extents may remain equal, so strict descent and eventual termination cannot be inferred. A repeated term adds no new restriction; bounded depth, resource budgets, candidate cap and state-aware deduplication are separate controls.

Pairwise traversal is different: adjacent edges may use different documents. For A={1}, B={1,2}, C={2}, A–B–C exists as a pairwise walk but A∩B∩C is empty (W04). For A={1,2}, B={2,3}, C={1,3}, every pair overlaps while triple overlap is empty (W05). A clique of pairwise relationships is not an n-ary conjunction. If a later system uses link prediction or rule bodies, explicitly state whether all premises share a document, exact occurrence, context, proof environment or independent documents linked by a checked relation. Same-document co-occurrence is not necessarily same sentence, same subject or same interpretation.

### 3.4. Source relatedness score versus a scoped reconstruction (III.D, p.4)

The paper prints the standardized statistic:

$$z=(y-np)/\sqrt{np(1-p)}.$$

It describes foreground size n, background frequency p, and joint occurrence y, but writes p=|D_vj|/|D_BG| even though background can be a proper subset of D; a nearby lookup also tags the destination with t_k rather than t_j. With an explicit common background B and foreground F⊆B, use N=|B|, n=|F|, K=|P(v)∩B|, y=|F∩P(v)|, p=K/N. The feasible count range is max(0,n+K−N)≤y≤min(n,K). If the printed D_vj is implicitly restricted to background, this reconstruction matches the intended ratio. If it is a global posting list, the printed ratio can exceed 1. Verify implementation before resolving this ambiguity. Reject or label undefined N=0, n=0, p∈{0,1}; do not silently set score to zero. F=B with 0<p<1 gives z=0 algebraically but no comparative foreground selection information. Zero overlap with a positive expected count can yield negative z even though the graph defines no materialized edge; absence of a candidate is not a measured negative score.

The source mentions sigmoid normalization to [-1,1] but does not specify its formula/parameter. A standard logistic has range (0,1); 2 logistic(z)−1=tanh(z/2) would be one possible strictly increasing transform, not a verified reproduction of the source. Finite z never reaches the endpoints under this transform. Threshold 0.5 would correspond to z=ln 3 only for that particular transform. Store raw score, transform ID and version; do not implement the paper's 0.5 threshold without knowing the transform and validating the use case. The paper's labels “perfectly related” and “no relationship” should be read as informal score descriptions; z=0 means observed equals expected under this statistic, not semantic independence in general.

**Directedness.** W_B(u,v)=W_B(v,u) but z depends on foreground size and destination marginal. With N=10, A={0,1}, Bnode={0,1,2,3}, y=2, z(A,Bnode)=1.732051 and z(Bnode,A)=1.500000 (W01). The projection is undirected; scored traversal must carry ordered source/destination and context. Confidence is directional too. A generic scalar weight on an unordered edge is insufficient.

**Sampling and inference.** The denominator is a binomial standard deviation, suitable as a ranking heuristic and as a standardization under a specified binomial null with known p and independent trials. When foreground is instead a uniformly sampled n-element subset of a fixed background of N with exactly K destination matches, the null count is hypergeometric, with variance n p(1−p)(N−n)/(N−1), N>1. The paper's actual foreground is query-selected, not demonstrated to be a random sample; neither null is automatically justified. If N=10,n=8,K=5,y=5, binomial variance=2, finite-population variance=4/9, exact null upper tail P(Y≥5)=2/9; paper-style z≈0.707107. This is a mathematical sensitivity example, not a proposed replacement ranking policy. Multiple comparisons across many candidates, selection after ranking, dependence, repeated resumes/duplicated documents, and shifting corpus composition require separate calibration. Duplicating all documents m times leaves empirical frequencies unchanged but multiplies z by √m (W03). A score is not a posterior probability, calibrated confidence, truth degree, or entailment certificate.

### 3.5. Consequent and antecedent scoring (V.B, pp.7–8, Figs.4–5)

**Source:** consequent scoring replaces relatedness with c=|F∩P(v)|/|F|; in the career-path setting fields are tagged by recency. The paper associates this with confidence of association rules. Correct for the empirical conditional fraction when foreground nonempty. Denote events A,C⊆B: support(A→C)=|A∩C|/|B|, confidence(A→C)=|A∩C|/|A| when |A|>0. Confidence(C→A) instead divides by |C|. For |B|=10, |A|=2, |C|=4, |A∩C|=2, support=0.2, forward confidence=1 and reverse=0.5 (W09). Neither a confidence of 1 in a finite corpus nor a high z establishes universal implication or causation. Preserve raw numerator/denominator, temporal role, data coverage and cohort definition.

**Printed antecedent formula issue (visually confirmed p.8):** first branch divides |D_vk∩D_FG| by |D_BG|, which is joint support if F is the starting consequent restricted to B, not confidence of the single-item antecedent. The second branch divides by the intersection of D_vj for j=2 through i and B; the candidate index is k and the prefix path ends at i. If k is the next extension beyond i, that denominator excludes the candidate and cannot in general be the extended antecedent extent. If their indices denote another convention, this must be specified. Figure 5 labels displayed numbers as confidence, but cannot by itself resolve the formula/implementation ambiguity. Do not silently correct source or claim an implementation bug. A defensible **candidate** formula for antecedent A=P(v₂)∩…∩P(vₗ)∩B and consequent C=P(v₁)∩B is |A∩C|/|A|. For an extension candidate w, replace A by A∩P(w) in both numerator and denominator; empty A is undefined. Compare to source implementation only in an authorized second pass.

### 3.6. Discovery is not deduction

The source's relatedness, query expansion and future root-cause uses propose association candidates. Logical consequence requires a declared logic and valid premises/rules; abduction requires an observation, background, candidate grammar, admissibility constraints and explanatory adequacy; induction needs generalization evidence. The indexed relationship `CO_OCCURS_IN` (with witnesses), inferred `STATISTICALLY_ASSOCIATED_WITH` (with scoped measure), hypothesis `POSSIBLE_RELATION` (with proposed interpretation) and independently admitted typed relation are different record kinds. Co-occurrence of A and B in a statement saying A does **not** support B still produces the same A/B document edge as a statement asserting support (W10), so the edge cannot certify the predicate's polarity. A missing edge is not evidence of falsity, and a negatively related score is not explicit negative support. No cross-context promotion or automatic ontology assertion.

## 4. LS2 — Critical inquiry

1. **Representation adequacy:** Does the index preserve all distinctions relevant to each declared semantic query? Figures 1–3 provide useful incidence and position mechanisms, but the paper does not prove full interpretation, phrase boundary, code execution or proposition preservation. Counterexamples W04–W07, W10 delimit the claim. A second pass should verify raw/token/field behavior in the released implementation, not assume every modern search-engine feature existed there.
2. **Scoring validity:** What statistical question does z answer, which foreground/background regime is appropriate, and how are sparse/undefined scores, dependence, multiple comparisons and duplicated sources handled? The source provides a heuristic and a domain example, not a calibration argument. Antecedent denominator and normalization require qualification. Separate ranking from confidence and admission.
3. **Empirical generalization:** Do the reported experiments establish transferable detection or reasoning performance? Employment corpora and analyst labels measure task-specific relevance. No supplied original data, independent replication, complete benchmark design, error bars for prediction/summarization or evaluation on repository/scientific semantics. Future causal/root-cause claims cannot be inferred. Require a small labelled, blinded corpus-specific evaluation before any engineering adoption.

## 5. LS8 — Fact check and evidence audit

| Claim or question | Classification | Scope / evidence |
|---|---|---|
| Shared document edges materialize iff witness set nonempty | Source-defined; reconstructed and checked | III.B–C pp.3–5; 256 finite pair configurations |
| The same overlap has symmetric relatedness | False in general | W01; source z uses ordered foreground/marginal |
| Full meaning is preserved by indexed terms/positions | Overbroad / unqualified | Query-fragment-specific losslessness requires proof; W07/W10 |
| Pairwise traversals preserve joint context | False in general | W04/W05; 4096 triple configurations |
| Foreground refinement shrinks witness sets | True under fixed B and conjunctive semantics | Fᵢ₊₁⊆Fᵢ; not for arbitrary query rewriting or version change |
| Score normalized to [-1,1] is calibrated semantic probability | Not established | III.D p.4; unspecified transform and null assumptions |
| Negative relatedness proves negation | False | Different statistical/epistemic objects; negative score and no edge differ |
| Antecedent score is standard association-rule confidence | Printed equation ambiguous/inconsistent | V.B p.8; first branch is joint support under natural reading; implementation unchecked |
| High confidence implies a universal rule | False | finite observed conditional frequency; out-of-corpus countermodels possible |
| Top-ranked traversal is complete for discovery | False in general | W08; local popularity top-1 can lose reachable joint witness |
| Same posting extent implies semantic identity | False | W06; profile and version-specific extensional equality only |
| Root-cause analysis is established by this experiment | Not established | VI p.9 future exploration, association cannot establish cause |
| Universal real-time performance | Not established | V p.6 author-reported timing ranges without detailed benchmark protocol; no reproduction |

### 5.1. Experiments and limits

**V introduction, p.6:** author-reported corpora are 3 million job postings and 1 million resumes with 3 million employment-history entries; separate graphs used. Reported unscored traversal gathers millions of nodes in a few milliseconds in their experiments; scored requests usually tens/hundreds of ms, intensive nested requests sometimes seconds. Hardware described only generically in this passage, not enough for a controlled performance claim. No throughput distribution, resource use, reproducible query suite, source extraction correctness, comparator or controlled indexing cost reported there. Treat as a specific historical system report. Do not rank graph library options by these figures or extrapolate to the user's repository.

**V.A pp.6–7, Table III:** 2.26 million co-term pairs considered, 1.77 million (reported 78%) blacklisted under relatedness <0.5. Ratio using rounded counts = 78.3186%, compatible with reported rounding. An analyst randomly selected 500 from the blacklist; 475 were judged not related, 25 related, according to search suggestion usefulness. The estimate 475/500=0.95 is *precision of the blacklist* when blacklist=positive prediction of noise (equivalently, conditional non-relevance among removed pairs); it is not full classifier accuracy, noise recall, or precision of retained pairs. Illustrative Wilson interval [0.927232,0.965906] under independent Bernoulli sample model; actual design/cluster dependence and analyst label reliability not established. No retained-pair sample reported, so overall confusion matrix unidentifiable. One analyst's relevance judgment is not logical truth and no interrater agreement is supplied. Threshold selection/validation split not shown. Table III examples are illustrative.

**V.B pp.7–8, Figs.4–5:** career paths use recency-indexed fields and conditional frequency. Figure 4 reports examples such as Senior Buyer confidence 0.09 and Operations 0.025 in the illustrated path; these are source-reported association estimates, not externally verified predictions. Figure 5 displays antecedent search expansion and support/confidence examples. No held-out time split, calibration, recall/precision, uncertainty, leakage audit, baseline comparison or prospective validation supplied in these sections. Temporal tag chronology matters; training and evaluation must separate source persons/episodes and future outcomes. Associations are not transition mechanisms or causal effects.

**V.C pp.8–9, Table IV:** example of a new job posting ranked by topic-related phrases, with an external entity extractor and job title foreground query. Phrase ranking can support retrieval and discovery; it does not reconstruct propositions, dependencies, assumptions, qualifiers or omitted exceptions. The source gives an illustrative result, not a comparative summarization evaluation. Proposed expansion to terms not in the document must be explicitly marked external hypotheses rather than quotations/source facts.

**VI–VII:** future user-defined scores, tf-idf prefilter, semantic search, trends, recommendation, root-cause and anomaly/abuse detection are proposals or use-case possibilities, not newly validated experiments. Section VII's contrast with traditional DFS/BFS is not a theorem: other graph systems can use filtered/ranked traversal, and a single index operation per level is not a bound for all branching, enumeration or ranking work. If b candidates per prefix and depth L, an unrestricted candidate path tree can have sum_{i=1}^L b^i prefixes (before pruning); actual complexity depends on data structures, scoring, caching and corpus statistics. Bounded top-k is a policy, not proof of completeness. Defer real benchmark and complexity analysis until a concrete consumer is selected.

## 6. LS9 — Assumptions, dependencies and failure consequences

| ID | Assumption required for a candidate transfer | Failure consequence / required control |
|---|---|---|
| A01 | Finite explicitly scoped corpus with stable document IDs and version | Wrong universe, counts, or mixed snapshots; bind manifest and scope |
| A02 | Two indexes agree on the same incidence relation and declared field/tag/analyzer profile | Missing or fabricated edges; independent row-scan comparison and coverage |
| A03 | Positional/field constraints are preserved wherever query semantics needs them | False phrase and cross-context matches; distinguish exact position witnesses from document AND |
| A04 | Compound expression has declared syntax and evaluation semantics | Same text may denote different extent; explicit AST, operator and analyzer version |
| A05 | Background restriction is applied consistently and foreground lies in background | Impossible count ratios and invalid z; enforce 2×2 count-table constraints |
| A06 | Nonempty foreground and appropriate marginal when computing standardized statistic | Undefined denominator; typed UNDEFINED/DEGENERATE, not arbitrary zero |
| A07 | Null-model and independence/sampling assumptions when statistical significance is claimed | Misleading p-values and confidence; ranking-only without calibration; cluster-aware validation if selected |
| A08 | Counts have a declared unit and duplication policy | Repeated copies can inflate apparent strength; occurrence, document and independent-source counts differ |
| A09 | Every path's witness semantics is explicit | Pairwise adjacency mistaken for conjunctive support; retain cumulative extent or checked cross-document join |
| A10 | Complete enumeration or explicitly bounded/pruned discovery | Missing candidate not false; record candidate family, limits, cutoff and completeness |
| A11 | Score transformation, ordering, threshold and ties are authorized and reproducible | Opaque ranking; no universal threshold or tie-breaking by arbitrary identifier |
| A12 | Temporal field roles and evaluation separation are sound | Future information leakage and false predictive value |
| A13 | Independent semantic/domain validation exists before accepting candidate claims | Association masquerades as typed fact, entailment or causal diagnosis; fail closed |
| A14 | Version-bound receipt/provenance retains raw source, interpretation and witnesses | Cached stale edges or cross-holder/context evidence; re-evaluate or HOLD |

These assumptions are split into representation, mathematical, empirical and authority obligations. Satisfying representation assumptions does not establish domain truth. Corpus coverage of all relevant occurrences and propositions remains an engineering correspondence task, not a consequence of indexing.

## 7. Bounded mathematical examination and reproducibility

**Executed:** deterministic Python 3 standard-library script, no external libraries or random seed. Shared universe of four documents. This is a separate supplemental examination and does not consume or claim completion of S06's original two-graph experiment. Enumeration is exhaustive only for this stated finite profile; the reference scan and posting intersection share a synthetic incidence inventory, not independent verification of the paper's source code or a real corpus.

| Check family | Configurations | Outcome |
|---|---:|---|
| Pairwise witness reconstruction, symmetry and cardinality | 256 | Passed |
| Three-node conjunctive witness reconstruction, grouping and nesting | 4,096 | Passed |
| Scoped foreground/background/destination constraints and exact hypergeometric moments when defined | 1,296 | Passed |
| Named positive/adverse discriminators W01–W10 | 10 | Passed |

Counts are configurations checked, not independent experimental samples or statistical evidence. For finite sets of four documents there are 16 possible postings; 16² pair cases and 16³ triple cases. For each document, foreground/background membership has three admissible states and destination membership two; (3×2)^4=1296 scoped cases. Within nondegenerate cases the exact rational hypergeometric distribution was enumerated and checked for normalization, expected value and variance. This does not validate the binomial null on employment data.

| Witness | Expected discriminator | Observed result |
|---|---|---|
| W01 | Symmetric posting overlap need not give symmetric z | 1.732051 vs 1.500000 |
| W02 | Empty foreground and endpoint marginal make z undefined | Returned `None` for invalid/degenerate score requests |
| W03 | Duplicate every document four times with unchanged empirical frequencies | z doubles to 3.464102 |
| W04 | Pairwise path A–B–C can lack joint witness | Empty triple intersection |
| W05 | Pairwise clique can lack joint witness | All three pair intersections nonempty; triple empty |
| W06 | Snapshot-local equal extents may diverge after update | Equal initial postings; unequal next postings |
| W07 | Document AND does not determine ordered phrase | AND={0,1}; phrase={0} |
| W08 | Local top-1 popularity can omit a valid deeper conjunctive target | Common branch has no target; rare branch does |
| W09 | Conditional direction differs; joint support is not confidence | 1, 1/2, 1/5 respectively |
| W10 | Endpoint co-occurrence cannot recover assertion polarity | Both synthetic opposite-polarity statements contain a,b |

The ten named witnesses are bounded reference discriminators. They do not claim actual NLP extraction correctness, actual retrieval recall, independent corpus validity, or proof of the source implementation's behavior. W08 concerns a local popularity-ranked pruning example; it does not claim the particular z-score ranking behaves identically in every corpus.

### Replay (copy to a research-only temporary Python script)

```python
from itertools import product, combinations
from math import sqrt, comb, isclose
from fractions import Fraction

# Research-only, deterministic, Python 3 standard library.
D = frozenset(range(4))
sets = [frozenset(i for i in D if m & (1 << i)) for m in range(16)]
pair_checks = triple_checks = context_checks = 0
for a, b in product(sets, repeat=2):
    # independent document-row scan vs posting intersection
    row = frozenset(d for d in D if d in a and d in b)
    assert a & b == row == b & a
    assert len(a & b) <= min(len(a), len(b))
    pair_checks += 1
for a, b, c in product(sets, repeat=3):
    row = frozenset(d for d in D if d in a and d in b and d in c)
    assert (a & b) & c == a & (b & c) == row
    assert row <= a & b
    triple_checks += 1
# Background restriction and conditional frequency domains, all 4-document sets.
for bg, fg, dest in product(sets, repeat=3):
    if not fg <= bg:
        continue
    n, N, K, y = len(fg), len(bg), len(dest & bg), len(dest & fg)
    assert 0 <= K <= N and 0 <= y <= min(n,K)
    assert y >= max(0,n+K-N)
    if n:
        assert 0 <= Fraction(y,n) <= 1
    if N:
        assert 0 <= Fraction(K,N) <= 1
    if 0 < n < N and 0 < K < N:
        probs = [Fraction(comb(K,k)*comb(N-K,n-k),comb(N,n)) for k in range(max(0,n+K-N),min(n,K)+1)]
        ks = range(max(0,n+K-N),min(n,K)+1)
        mu = sum(k*p for k,p in zip(ks,probs))
        var = sum((k-mu)**2*p for k,p in zip(ks,probs))
        p = Fraction(K,N)
        assert sum(probs)==1 and mu==n*p
        assert var==n*p*(1-p)*Fraction(N-n,N-1)
    context_checks += 1

def z(N,n,K,y):
    if not (0<n<=N and 0<K<N and max(0,n+K-N)<=y<=min(n,K)):
        return None
    p=K/N
    return (y-n*p)/sqrt(n*p*(1-p))

# 10 named adverse/positive discriminators (not independent empirical experiments).
A={0,1}; B={0,1,2,3}
zab=z(10,2,4,2); zba=z(10,4,2,2)
assert zab!=zba and A&B==B&A                           # W01
assert z(10,2,0,0) is None and z(10,2,10,2) is None and z(10,0,4,0) is None # W02
assert isclose(z(40,8,16,8),2*zab)                    # W03 duplicate every document 4x
x={0}; y={0,1}; w={1}
assert x&y and y&w and not x&w and not x&y&w          # W04 pairwise walk not joint context
x={0,1}; y={1,2}; w={0,2}
assert x&y and y&w and x&w and not x&y&w              # W05 even triangle not joint witness
# same current posting extent, divergent next snapshot
old_rows=[{"a","b"},set()]; new_rows=[{"a","b"},{"a"}]
post=lambda rows,t:{i for i,r in enumerate(rows) if t in r}
assert post(old_rows,"a")==post(old_rows,"b") and post(new_rows,"a")!=post(new_rows,"b") # W06
# positional phrase vs document-level AND; both terms present in both docs
rows=[['a','b'],['b','a']]
and_docs={i for i,r in enumerate(rows) if {'a','b'}<=set(r)}
phrase_docs={i for i,r in enumerate(rows) if any(r[j:j+2]==['a','b'] for j in range(len(r)-1))}
assert and_docs=={0,1} and phrase_docs=={0}           # W07
# top-1 by local popularity loses a valid descendant under conjunctive traversal
root={0,1,2}; common={0,1}; rare={2}; target={2}
assert len(root&common)>len(root&rare) and not root&common&target and root&rare&target=={2} # W08
# directed empirical confidence and joint support differ
assert Fraction(2,2)==1 and Fraction(2,4)==Fraction(1,2) and Fraction(2,10)==Fraction(1,5) # W09
# identical document incidence for contradictory predicate statements; no logical direction recovered
texts=[['a','supports','b'],['a','does','not','support','b']]
assert all({'a','b'}<=set(r) for r in texts) and texts[0]!=texts[1] # W10
# Additional exact arithmetic: sampling correction + blacklist conditional estimate.
N,n,K,k=10,8,5,5
p=Fraction(K,N); binvar=n*p*(1-p); hv=binvar*Fraction(N-n,N-1)
tail=Fraction(comb(K,k)*comb(N-K,n-k),comb(N,n))
# Wilson interval, illustrative only under independent Bernoulli sample model
ph=475/500; q=1.959963984540054; denom=1+q*q/500
center=(ph+q*q/(2*500))/denom; half=q*sqrt(ph*(1-ph)/500+q*q/(4*500**2))/denom
print(f'pair checks={pair_checks}; triple checks={triple_checks}; scoped configurations={context_checks}; named discriminators=10')
print(f'z(A,B)={zab:.6f}; z(B,A)={zba:.6f}; duplicate x4 z={z(40,8,16,8):.6f}')
print(f'binomial variance={binvar}; hypergeometric variance={hv}; exact upper-tail={tail}; z={z(N,n,K,k):.6f}')
print(f'blacklist conditional estimate={ph:.4f}; Wilson illustrative 95%=[{center-half:.6f},{center+half:.6f}]')
```

Observed stdout:

```text
pair checks=256; triple checks=4096; scoped configurations=1296; named discriminators=10
z(A,B)=1.732051; z(B,A)=1.500000; duplicate x4 z=3.464102
binomial variance=2; hypergeometric variance=4/9; exact upper-tail=2/9; z=0.707107
blacklist conditional estimate=0.9500; Wilson illustrative 95%=[0.927232,0.965906]
```

## 8. Provisional mathematical foundation intake (paper-local keys)

**Common metadata for every record:** version 1 / 2026-12-09; source SKG16 with exact locators below; attributed statements marked source/reconstruction; mathematical disposition PENDING, work QUEUED subject to integration triage, reviewer unassigned, engineering admission NONE. Existing MF-A identifiers cited below refer to the last verified B3 baseline or earlier records and are **proposed links**, not newly checked dependencies against the current main branch. Do not allocate MF-A-0081 onward: S05 or other work may have already occupied them. Deduplicate against active/historical registers; extend existing candidate where adequate rather than create duplicate. New IDs only when main is verified. No arbitrary quota.

### SKG16-MF01 — Dual index incidence correspondence

**Type:** Proposition candidate / source reconstruction. **Unit:** S02, S06. **Provenance:** III.B–C pp.3–4, Fig.2(a) p.5. **Setting:** finite V,D, fixed incidence I⊆V×D, forward P, reverse Q. **Statement:** d∈P(v) iff v∈Q(d) exactly when both encode the same I; reconstruct I from either fully specified direction. **Argument:** both definitions enumerate identical ordered pairs. Separate consistency of the indexes from correctness against actual raw source. **Evidence:** pair/triple row scan reference; exact real reverse-index correspondence not tested. **Proposed relations:** RELATED_TO MF-A-0015/0016, MF-A-0014; REQUIRES fixed identity, scope and inventory. **Next:** qualify source/analyzer/position correspondence for selected query grammar; distinguish term occurrence from document membership.

### SKG16-MF02 — Witness-set projection and count matrix

**Type:** Proposition candidate. **Unit:** S02/S06. **Provenance:** III.B–C; Fig.2(b). **Setting:** finite tagged atomic nodes, document background B; binary incidence matrix M restricted to B. **Statement:** W_B(u,v)=P(u)∩P(v)∩B is symmetric and |W_B|=(MMᵀ)uv; undirected edge iff nonempty, excluding loops by convention. **Argument:** sum of products of binary membership indicators. **Evidence:** 256 pair configurations verify symmetry and count bounds; matrix identity proof sketch, not an executed matrix-library test. **Proposed relations:** RELATED_TO MF-A-0015/0016; QUALIFIES graph carrier/projection. **Next:** prove grouped witness and identity preservation in actual adapters; raw occurrence and duplicate source counts separate.

### SKG16-MF03 — Scoped Boolean query evaluation and extensional congruence

**Type:** Proposition candidate / formalization. **Unit:** S02/S05/S07/S06. **Provenance:** III.C, Fig.2(c). **Setting:** fixed B/profile σ, expressions in finite Boolean grammar interpreted by document extents. **Statement:** if Eσ(q)=Eσ(q′), substituting q for q′ within any set-valued Boolean expression under same σ preserves the result. **Argument:** structural induction on AND, OR, NOT; each operator acts solely on extents. **Evidence:** W06 bounds the claim across version changes; general structural induction is a proof sketch. **Proposed relations:** SPECIALIZES MF-A-0004/0009/0055/0060; QUALIFIES MF-A-0061/0062. **Next:** deduplicate against these before adding; phrase/proximity, occurrence, scoring and metadata operations need their own congruence criteria. No identity of meaning.

### SKG16-MF04 — Conjunctive path context is a nested witness family

**Type:** Proposition candidate. **Unit:** S06. **Provenance:** III.D p.4 and Fig.3(b) p.6; reconstructed clean recurrence. **Setting:** fixed B, finite postings, ordered traversal with F₀=B, Fᵢ=Fᵢ₋₁∩P(vᵢ). **Statement:** Fᵢ= B∩⋂_{j≤i}P(vⱼ); Fᵢ₊₁⊆Fᵢ; final extent invariant under permutation for fixed conjuncts. **Argument:** induction, associativity/commutativity, monotonic shrinking; weights and search policy can remain order-dependent. **Evidence:** 4096 triple cases, W04/W05; no arbitrary Boolean traversal equivalence. **Proposed relations:** RELATED_TO MF-A-0030/0019/0044; QUALIFIES MF-A-0043 (strict progress not implied). **Next:** qualify state identity and bounded exploration independently; no termination claim from non-strict set inclusion.

### SKG16-MF05 — Pairwise overlap does not entail joint witness

**Type:** Counterexample. **Unit:** S02/S03-I/S06. **Provenance:** III.B–D, Fig.3; our discriminator. **Setting:** three distinct terms, document-level co-occurrence. **Statement targeted:** all pair overlaps nonempty implies triple overlap nonempty. **Witness:** A={1,2}, B={2,3}, C={1,3}; pair overlaps {2},{3},{1}, triple empty. Simpler walk W04 lacks endpoint edge. **Evidence:** W04/W05 replay. **Proposed relations:** RELATED_TO MF-A-0006/0008/0017/0019/0022, not claimed identical to probabilistic joint feasibility or quotient-path theorem. **Next:** retain n-ary witness identities; disallow inferred conjunction from pairwise edges without extra witness.

### SKG16-MF06 — Scoped 2×2 table feasibility

**Type:** Proposition candidate. **Unit:** S06/S08. **Provenance:** III.D p.4 reconstruction of background scope. **Setting:** B finite, F⊆B and destination event C⊆B; N=|B|,n=|F|,K=|C|,y=|F∩C|. **Statement:** with integers 0≤n,K≤N, feasible y exactly in [max(0,n+K−N),min(n,K)]. **Argument:** four disjoint cells y,n−y,K−y,N−n−K+y nonnegative; conversely partition N labelled documents into these sizes. **Evidence:** 1296 scoped configurations checked necessary bounds; sufficiency argument by construction. **Proposed relations:** RELATED_TO MF-A-0005/0006; REQUIRES finite set counts. **Next:** verify common universe and actual index coverage; no extrapolated population probability.

### SKG16-MF07 — Score domain, direction and non-edge separation

**Type:** Counterexample / formalization. **Unit:** S06/S08. **Provenance:** III.C–D p.4. **Setting:** valid counts of MF06, n>0, 0<K<N, fixed B. **Statement:** z is generally asymmetric under foreground/destination reversal although witness set symmetric; degenerate cases require typed undefinedness; nonempty-edge criterion differs from score sign. **Evidence:** W01–W02; for y=0 with positive expectation, z<0 but no materialized edge. **Argument:** denominator/marginal changes with ordering. **Proposed relations:** REQUIRES SKG16-MF06; RELATED_TO MF-A-0023/0024. **Next:** verify score transform from released code if selected; do not assign undirected scalar or negative epistemic sign automatically.

### SKG16-MF08 — Conditional frequency and antecedent denominator

**Type:** Definition / counterexample. **Unit:** S06/S08. **Provenance:** V.B pp.7–8, Fig.5; printed vs reconstructed formula. **Setting:** nonempty B and antecedent A⊆B, consequent C⊆B. **Statement:** support=|A∩C|/|B|; confidence=|A∩C|/|A| if |A|>0; converse generally differs. For conjunction extension w, antecedent becomes A∩P(w), not prior A. **Evidence:** W09 1,1/2,1/5. **Proposed relations:** REQUIRES SKG16-MF06; RELATED_TO MF-A-0031/0034/0038. **Next:** source-code verification of p.8 denominator; calibrated probability and out-of-corpus consequence not established.

### SKG16-MF09 — Finite-population versus binomial variance

**Type:** Proposition candidate / scope correction. **Unit:** S06/S08. **Provenance:** III.D p.4; our standard statistical reconstruction. **Setting:** N>1 fixed labelled documents, K destination matches, uniformly sampled n-subset without replacement. **Statement:** Y follows hypergeometric distribution P(Y=j)=C(K,j)C(N−K,n−j)/C(N,n); E[Y]=np, Var[Y]=np(1−p)(N−n)/(N−1). **Argument:** exchangeable sample indicators have marginal p, pair covariance −p(1−p)/(N−1); sum variances/covariances. **Evidence:** exact rational enumeration for nondegenerate scoped configurations and numerical example §3.4. **Proposed relations:** REQUIRES SKG16-MF06; RELATED_TO SKG16-MF07 and MRB-004. **Next:** independent qualification of assumptions and proof; no claim actual query-selected F random, nor recommendation to use exact p-values for ranking without correction/validation.

### SKG16-MF10 — Score scaling under uniform corpus duplication

**Type:** Proposition candidate / adverse witness. **Unit:** S06/S08/S11. **Provenance:** III.D p.4; our reconstruction. **Setting:** valid z counts, m positive integer, all documents copied m times into distinct index IDs, identical incidence; N′=mN,n′=mn,K′=mK,y′=my. **Statement:** p′=p, conditional frequency unchanged, z′=√m z. **Argument:** substitute scaled counts. **Evidence:** W03 m=4. **Proposed relations:** REQUIRES SKG16-MF06/07; RELATED_TO MF-A-0021 (count semantics), identity/provenance records. **Next:** declare source duplication and independent evidence policy; no claim all repeated real data should be deleted.

### SKG16-MF11 — Local ranking cannot certify exhaustive discovery

**Type:** Counterexample. **Unit:** S06/S09. **Provenance:** III.E pp.4–5 and VII p.10; our witness. **Setting:** local top-1 by popularity, conjunctive traversal, fixed candidate tags; root={0,1,2}, common={0,1}, rare={2}, target={2}. **Statement targeted:** retaining top local branch preserves all valid deeper joint witnesses. **Witness:** common wins by 2 vs 1 and has no target witness; rare∩target={2}. **Evidence:** W08. **Proposed relations:** RELATED_TO MF-A-0025/0028/0042/0069; REQUIRES SKG16-MF04 for witness interpretation. **Next:** separate bounded discovery stop from exact absence certification; if consumer needs complete output, use exact or separately certified pruning algorithm. No global bound on real traversal inferred.

### SKG16-MF12 — Typed association-to-hypothesis admission boundary

**Type:** Engineering correspondence hypothesis / formalization problem. **Unit:** S06/S08/S09/S11. **Provenance:** III.C–E and VI; candidate transfer, not source theorem. **Setting:** versioned indexed witness, ordered scoring contract, candidate semantic relation and external domain checker. **Problem:** define typed record and admission transition that cannot equate co-occurrence, ranking, empirical confidence, consequence, negation, causal interpretation and accepted claim. **Evidence:** W10 polarity counterexample, W06 version identity, W08 incompleteness. **Proposed relations:** REQUIRES independently qualified scope/coverage and semantic correspondence; RELATED_TO MF-A-0014/0023/0024/0025/0038/0062/0069/0070/0079. **Next:** bind exact source occurrence and relation interpretation, verify currentness, evidence validity, conflicts and authorization; no production rule selection.

## 9. Candidate architecture and bounded acceptance discriminators

Do not introduce a new engine merely because the article calls its model a knowledge graph. Candidate responsibility assignment, subject to existing repository interfaces: Graph Engine can offer neutral incidence/set operations (or adapters for appropriate libraries); Semantic Engine owns typed query semantics and relation kind; retrieval index adapter owns exact index correspondence, scoped discovery owns enumeration and ranking; Audit Engine/Supervisor consume hypotheses through existing evidence/admission contracts. Graph backend selection based on relevance to operation/profile, not speed competition. No LLM or model authority in retrieval output.

### 9.1. Proposed receipt shape (illustrative fields, not a schema change)

```yaml
kind: DISCOVERY_HYPOTHESIS
source_manifest: {snapshot: ..., corpus_scope: ..., content_hash: ...}
index_profile: {version: ..., analyzer: ..., tag_schema: ..., index_generation: ...}
query: {expression_id: ..., canonical_ast: ..., field_scope: ...}
traversal: {ordered_nodes: [...], semantics: CONJUNCTIVE_DOCUMENT_WITNESS}
counts: {background_N: ..., foreground_n: ..., destination_K: ..., overlap_y: ...}
score: {measure: ..., transform: ..., version: ..., definedness: ...}
witnesses: {document_ids: [...], occurrence_locators: [...], coverage: ...}
search: {depth_cap: ..., candidate_cap: ..., threshold: ..., tie_policy: ..., stop_reason: ..., completeness: ...}
interpretation: {proposed_relation: ..., explicit_assumptions: [...], scope: ...}
admission: {status: PROPOSED, independent_checker_receipt: null, authority: null}
```

An index checker can independently verify membership, intersections, scope and counts against a fixed admitted inventory. This does not check the truth of a proposed domain predicate. Separate checks are needed for interpretation, binding/units (science), static/runtime correspondence (software), contradiction context and authorized application. Distinguish `COMPLETE` exact scoped enumeration, `TRUNCATED`, `UNDEFINED_SCORE`, `STALE`, `ERROR`, `HOLD`; incomplete discovery cannot produce a closed-world negative. If support/score are recomputed after changes, preserve old receipt for history, invalidate active receipt unless requalified. No claim that these statuses match exact existing repository enum names.

### 9.2. Examples for later bounded evaluation, not actual repository findings

- **Repository audit:** document = explicitly defined file, symbol-scoped chunk, or revision-bound occurrence collection. A frequently co-occurring API and error token proposes an investigation, not a call/dependency, vulnerability, defect or causal root. Verify actual AST/call/control/data flow and source witness before accepting. Copy-pasted/generated files may duplicate evidence; distinguish file count from independent implementations.
- **Scientific Supervisor:** document = article, section, equation context or experiment record under a declared granularity. A material law and a boundary-condition term co-occurring may suggest a candidate link. Verify equation meaning, variable binding, units, assumptions, applicability and independent source authority. Co-occurrence across unrelated sections cannot establish implication or a shared model. Negation and contradictory experiments remain represented.
- **LLM grounding:** use discovery to generate retrieval candidates, then require actual source spans and independently checked claims. Candidate absent from indexed top-k remains unknown. Text supplied by LLM is not an index witness or authority.

## 10. Repository integration map (provisional, no writes)

Base folder previously verified on main: `docs/research/semantic-engine/`. Last verified prior B3 research commit `92a8e83e1d476c70799afdd197f823cdc01546b4`, correction `562827c6c017b8d62bf2470560cdf66442f4d75c`. Prior active count 80 is a **historical checkpoint**, not a current allocation source. User requested S06 continuation previously; exact approved S06 source set and current S05 state were not recoverable from GitHub. The recovered research roadmap describes S06 as bounded hypothesis generation/discovery; do not promote this article to R5 core or close S06 from this document.

| Destination / topic | Content to integrate | Source/record keys | Integration instruction |
|---|---|---|---|
| S06 — discovery (primary) | Lazy materialization, conjunctive context, association vs hypothesis, bounded search/score semantics, adverse cases, admission contract | §§1–7, 9; MF04–12 | Supplemental paper record; link to approved S06 unit after retrieving actual path and scope; no change to original fixture caps without approval |
| S02 — graph representations of meaning | Incidence carrier, grouped document witnesses, projection limits, query materialization | §§2,3.1–3.3; MF01–05 | Cross-reference supplemental report; do not rewrite accepted S02 pilot or select a different carrier |
| S05 — structural/operational/denotational correspondence | Index/row correspondence, exact fragment vs lossless claim, expression-to-extent map and independent oracle | §§3.1–3.3,7; MF01–04 | Check S05 actual status and existing representations before integration; supplement only |
| S04 — ontology/constraints | Co-occurrence not typed ontology relation, extraction vs validation | §§2,3.6 | Reference in conceptual synthesis, not formal ontology selection |
| S07 — identity/context | Same current extent does not imply identity or update equivalence | §3.2 W06; MF03 | Reuse existing identity lanes and MF-A-0061/0062 |
| S08/B1–B3 — epistemic state and maintenance | Score ≠ belief/truth, negative score ≠ negative support, versioned evidence, suspension and protected acceptance | §§3.4–3.6,6,9; MF06–10/12 | Cross-reference only; no change to verified B1–B3 dispositions |
| S03/I1–I3 — consequence/inference | Co-occurrence and confidence ≠ implication; pairwise vs grouped witnesses | §§3.3,3.5–3.6; MF05/08/12 | Reuse existing inference boundaries; no full I3 closure |
| S09 — LLM grounding | Retrieval ranking as candidate mechanism and independent check; cutoff vs absence | §§5,9; MF11–12 | Use only if selected and compatible with existing bounded S09 fixtures |
| S10 — neurosymbolic integration | Optional statistical proposer vs symbolic checker | §§2,3.6,9 | Reference architecture pattern, no learning/training or added comparison required |
| S11 — software/science | Source granularity, occurrence identity, provenance and domain validation | §§3,9; MF10/12 | Link to actual consumer; no universal cross-domain semantics claim |
| S12 — integration | Shared responsibility and source/currentness/admission separation | §§1,9 | Candidate cross-unit synthesis, not implementation |

### Integration checklist after connectivity recovery

1. Fetch current main and S05/S06 R5 ledger; inspect `Source-register.md` for DOI/arXiv/title/hash duplicates and existing source keys. If present, reuse ID; otherwise append as supplemental source, owner-authorized in this turn. Do not assume new U33 or PE-33.
2. Store this report in the existing research directory, suggested descriptive file `Supplement-SKG16-semantic-knowledge-graph-pass1.md` unless the repository convention requires a different location. Preserve the exact source fingerprint, version, locators and limitations. Do not silently rewrite the source formula or previously closed reports.
3. In `Literature-review-proposal-R5.md`, `README.md`, and actual S06 record, link as supplemental research, not formal S06 closure. Add only focused cross-references to existing S02/S05/S07/S08/S09/S11 as warranted, with status unchanged unless independently justified.
4. Compare SKG16-MF01..12 against `primary-examination/MF-formal-candidates.md`, `Mathematical-foundation-register.md`, `MF-routing-index.md`, `MF-record-standard.md`, and relevant prior PE/S records. Reuse/generalize/qualify existing candidates; allocate IDs from actual head only for genuinely distinct records. Preserve historical 452 groups and prior active candidate bodies; append deltas rather than silently replace. Keep each item pending; this examination did not independently qualify mathematics. Check dependencies for cycles and validate links, count, ID uniqueness and old record preservation.
5. Route deferred work into existing `primary-examination/MF-research-backlog.md` and `Conceptual-research-backlog.md`; inspect package scopes, avoid duplication. No official OI entry unless actual owner workflow and verified relevance require it. Documentation only, atomic commit preferred; verify commit, changed paths and latest branch contents. Do not proceed to another unit automatically.

## 11. Residual research backlog (local keys; proposed mapping)

The following are work items, not defects established in this repository. Existing package routes are provisional, based on prior verified register descriptions; confirm exact IDs/scopes during integration. Essential obligations for any selected scope must be met or that scope narrowed/blocked.

| Local work key | Deferred question and reason | Proposed existing route / trigger and deliverable |
|---|---|---|
| SKG16-D01 | Formula/code correspondence: sigmoid, p background restriction, path index variables, antecedent denominator, empty/zero count handling. Code not inspected. | MRB-010 (correspondence) and MRB-004 (quantitative) candidate; activate if selecting source scoring; pinned implementation/version, exact tests against formulas, discrepancy record |
| SKG16-D02 | Retrieval fragment preservation: analyzer, field/phrase/proximity, wildcard/negation and compound query semantics. Cannot infer full losslessness. | CRB-002/MRB-010 candidate; activate on actual query consumer; precise grammar, encode/decode/evaluation proof, source occurrences and adverse cases |
| SKG16-D03 | Statistical calibration, dependence, multiplicity, rare counts, null model, confidence intervals, provenance duplication. No empirical selection. | MRB-004/CRB-005 candidate; activate if numerical score needed for decisions; defined target, sampling model, labelled evaluation and error bounds |
| SKG16-D04 | Actual complexity/storage and pruning/certified enumeration; historical performance claims lack reproducibility here. | MRB-010/appropriate search package after inspection; activate for concrete consumer; exact coverage and resource semantics; compare methods by suitability |
| SKG16-D05 | Scientific/software domain transfer: relation grammar, code/physics validation, evidence grounding, disambiguation. | CRB-003/004 and MRB-010 candidate; only bounded selected consumer; independent reference corpus and checking contract |
| SKG16-D06 | Temporal association, confounding and causal discovery: source career path examples not causal proof. | CRB-004/005 and quantitative MRB package if relevant; activate only for explicit temporal/causal requirement; identified estimand, leakage controls, validation or countermodel |
| SKG16-D07 | Incremental snapshot consistency, cache invalidation and duplicate-document policy. | MRB-006/010 candidate; verify against existing reason-maintenance/identity architecture; no claim source implements truth maintenance |

## 12. Recommendation for further passes

**A second pass is warranted** before any adoption of the article's scoring or traversal algorithm. Pass 1 already extracts and routes the conceptual/mathematical contribution. Pass 2 should be limited to source/implementation correspondence and scoring semantics: pin the `dsaa2016` source revision if accessible; inspect actual ranking, normalized transform, count scoping and antecedent handling; build a small independent reference fixture for source behavior; compare published formulas and code; record any unsupported or contradictory claim. If GitHub remains unavailable, a source-only second pass can still deepen the math and derive exact score sensitivity and partial-coverage counterexamples, but must keep code correspondence blocked. Do not call a source-only pass a reproduction.

A third pass is **conditional, not mandatory**: if the owner chooses a concrete S06/S09/S11 consumer, design a bounded discovery experiment on versioned synthetic code/scientific corpora, with explicitly labelled target relations, negative controls, independent domain checking, and no score-to-truth promotion. It should compare declared query semantics and candidate coverage rather than graph library speed. Retain R5 caps or request explicit changes if a new experiment exceeds them. No further work automatically authorized by this report.

**Stop:** Pass 1 completed locally. S06 research supplement ready for later repository reconciliation, not committed. Source/implementation correspondence, current register reconciliation, independent qualification, actual consumer validation and engineering admission remain pending. Do not treat the service failure as absence of relevant scholarly research. Do not infer completion of S05/S06.

### Recommended questions

1. Can you perform Pass 2 on Grainger et al.'s SKG, rigorously comparing the printed relatedness and antecedent formulas with their original implementation and a small independent oracle?
2. Under what query-language and occurrence-preservation assumptions does the SKG's implicit incidence representation faithfully preserve a declared graph-discovery fragment?
3. How can S06 evaluate statistical association candidates on a bounded repository/scientific corpus without conflating co-occurrence, logical consequence, evidence and causal explanation?
