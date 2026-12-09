# SKG16 — Pass 2: mathematical and implementation correspondence

**Date:** 2026-12-09 | **Companion:** `SKG_2016_LS2-LS4-LS5-LS8-LS9_pass1.md` | **Modes:** LS2, LS4, LS5, LS8, LS9 | **Local disposition:** ACCEPTED_WITHIN_SCOPE for the supplementary mathematical examination; **BLOCKED_WITH_OWNER / source-access dependency** for historical implementation correspondence (no owner decision required until source access or selection of an alternative profile). All mathematical candidates remain PENDING independent qualification; engineering admission NONE. S06 supplemental intake, not S06 milestone closure.

## 0. Provenance, method and boundary

The authoritative paper is the exact supplied 10-page arXiv v2 PDF by Trey Grainger, Khalifeh AlJadda, Mohammed Korayem and Andries Smith, *The Semantic Knowledge Graph: A compact, auto-generated model for real-time traversal and ranking of any relationship within a domain* (2016), DOI [10.1109/DSAA.2016.51](https://doi.org/10.1109/DSAA.2016.51). Local PDF SHA-256 `0138398fe404c0c6c23ebf2059a22737842b8485e2d980f097596ee7813230c9`; Pass 1 SHA-256 `f30c58a4b3340845bb33b58198d810e594955ec36abf6ff48f8d20a9755e9a07`. Page references are 1-based PDF pages. Pass 1 was reopened; retain its complete article examination, MF01–MF12, D01–D07 and routing map. This pass adds qualifications rather than overwriting those records. The PDF pages 4 and 8 were rendered locally and visually inspected, particularly the equations and Figure 5. The unversioned [arXiv PDF](https://arxiv.org/pdf/1609.00464) yielded v2 text; versioned PDF request and remote screenshot attempts failed. No byte collation with remote copy claimed.

### Evidence tiers (not interchangeable)

| Key | Evidence | Access and scope |
|---|---|---|
| P | Supplied v2 PDF | Direct local page inspection, especially III.B–E, IV, V.A–C and Figs. 2–5 |
| H | [Paper-linked historical source `dsaa2016`](https://github.com/careerbuilder/semantic-knowledge-graph/tree/dsaa2016) | Blocked: GitHub connector branch lookup failed, public web path/tree/tag retrieval failed, local `git ls-remote` DNS failed; no commit SHA, file bodies, build or execution |
| R | [Public CareerBuilder repository README](https://github.com/careerbuilder/semantic-knowledge-graph) | Retrieved public master README listing request/response and option semantics; no pinned master commit or Java inspection |
| A | [Author presentation record](https://www.treygrainger.com/posts/presentations/the-semantic-knowledge-graph/) | Retrieved account linking original source and Solr contribution; attribution, not independent replication |
| S | [Apache Solr 9.3 JSON Facet API reference](https://solr.apache.org/guide/solr/9_3/query-guide/json-facet-api.html), relatedness section; [Solr 8.5.1 RelatednessAgg API](https://solr.apache.org/docs/8_5_1/solr-core/org/apache/solr/search/facet/RelatednessAgg.html) | Retrieved indexed official documentation excerpts; direct follow-up page open/find failed. Later Solr interfaces, not historical equivalence |
| J | [SOLR-9480](https://issues.apache.org/jira/browse/SOLR-9480?attachmentOrder=desc) | Retrieved indexed issue excerpt identifying contribution lineage; no patch inspection |
| T | [Stolwijk, Relatedness Aggregation in Elasticsearch, 2025](https://www.aryweb.nl/2025/06/24/relatedness-aggregation-in-elasticsearch.html) | Secondary indexed excerpt reproducing later `computeRelatedness` body; no pinned underlying source or full helper body; compare only, not original-code evidence |
| E | Embedded reference script and recorded output, §8 | Executed locally in Python; finite mathematical fixtures, not Solr execution or reproduction of CareerBuilder data |

ScholarGPT native arXiv exact v2 lookup failed internally. Pass 1's unsuccessful keyword fallback is retained in its manifest; no search counts or retrieved ScholarGPT records claimed for this pass. Public search was limited to the named paper and implementation lineage. Attempts to inspect Apache Java directly through GitHub/raw GitHub/Googlesource and a source mirror also failed. No new mandatory scholarly corpus, no systematic review. No writes to user's GitHub, no official OI update, no production design decision. The external documentation is used as comparative evidence, not a substitute for H. Access failure is not evidence that an implementation is missing or defective.

## 1. LS4 — Exact mathematical objects and correspondence

### 1.1 Three domains, not one universal foreground

Let `D` be a finite immutable inventory of document occurrences, `P(t)` a posting set under a fixed field/analyzer profile, `Q` a candidate-discovery extent, `F` a scoring foreground, and `B` a scoring background. Distinguish the following profiles:

- **NESTED:** F subset B subset D; this is the scoped reconstruction in Pass 1. A single 2×2 contingency table over B is legitimate.
- **SEPARATE:** F and B independently selected subsets of D, possibly overlapping or disjoint. A candidate may originate in Q without appearing in F. The two empirical rates can be compared, but the nested-table constraints and hypergeometric null do not automatically apply. Do not silently replace F with F∩B; doing so changes the question.
- **HISTORICAL:** the original 2016 plugin's exact domain derivation remains unknown until H is inspected.

Define n=|F|, N=|B|, y=|F∩P(t)|, K=|B∩P(t)|. General bounds are 0≤y≤n and 0≤K≤N. Under NESTED, additionally max(0,n+K−N)≤y≤min(n,K). That extra constraint follows by inclusion-exclusion; it is not a universal validation rule for all relatedness APIs. For separate F={1,2}, B={3,4}, P(t)={1,2,3}, counts (n,N,y,K)=(2,2,2,1) are valid but violate y≤K. Applying the nested invariant here would incorrectly reject a legitimate comparison. An explicit foreground/background query contract is necessary.

R documents independent candidate-generation, foreground and background query options. S describes comparison even between disjoint scopes. These findings support the separate-profile distinction at documentation level; they do not establish the implementation's exact intersection order or all permitted combinations. In particular, nested facet-domain restriction is not automatically applied to the background. Pass 1 MF06 should be qualified by the scope profile, not rejected. No empirical sampling claim follows from either profile.

### 1.2 Exact repair of the printed path expression (P p.4, III.B–D)

The paper defines `f(e_ij)=P(v_i)∩P(v_j)` and `g(e_ij,v_k)=f(e_ij)∩P(v_k)`; the printed path expression subsequently passes `D_v_k` (a set, rather than a node) as the second argument to g. Keep this as a type-level notation defect. A precise reconstruction for a path of length L≥3 with terminal candidate v_L is:

```
F = P(v1) ∩ P(v2)                         if L=3
F = intersection_{i=1..L-3} [P(vi) ∩ P(v(i+1)) ∩ P(v(i+2))]  if L>3
Y = F ∩ P(vL)
```

For L>3, the union of index windows [i,i+2] with i=1..L−3 is exactly [1,L−1]. Set intersection is associative, commutative and idempotent. Thus the corrected overlapping-window expression equals the intersection of every prefix posting, even with repeated terms. For L=3, the separate branch gives the same prefix semantics; for L=2, the source's direct pair case applies. This is a constructive reconciliation, not proof that the historical traversal evaluates this way. P uses n ambiguously for length and foreground size; reserve L and n. In NESTED, intersect the prefix with B; in SEPARATE, compute F using its separately declared restrictions.

The 37,376 path configurations in §8 compare this formula (after the argument-type correction) against document-by-document direct membership for 3 documents and lengths 3, 4, 5. All passed. The argument proves the stated set identity for arbitrary finite length; the test only guards the reference implementation over the declared small universe. This resolves a narrower mathematical issue in Pass 1 MF04/D01, without resolving source-code correspondence.

A path state must retain the ordered query sequence and tag/profile choices, not just the current extent. Permuting conjuncts leaves F unchanged, but may change the traversal policy, admissible successors, temporal role or explanation. Caching F by extent can accelerate extensional operations; it cannot erase path identity. Reuse S07 and MF-A-0061 where applicable.

### 1.3 Information loss even in a weighted projection

Pass 1 established that a pairwise clique need not have a joint document witness. A stronger adverse example now concerns the entire weighted co-occurrence matrix including diagonals. Use three terms a,b,c, four documents each:

- Corpus X: {a,b,c}, {a}, {b}, {c}.
- Corpus Y: {a,b}, {a,c}, {b,c}, ∅.

Both have the same number of documents, term marginals (2,2,2), pairwise counts (1,1,1), and hence the same Gram matrix M M^T, with diagonal 2 and off-diagonal 1. Any pairwise score determined solely by those counts, including the paper's pairwise z, is identical across the corpora. Yet their triple witness counts are 1 and 0. Empty document means no occurrence of these three indexed terms, not a necessarily empty raw source.

This shows that even retaining all pairwise counts and frequencies cannot reconstruct the full joint incidence semantics. It does not disprove the paper's document-carrier architecture: precisely that carrier retains the information that the projection loses. It supports preserving source identity, joint postings and occurrence data instead of replacing them with a scored ordinary graph. Qualify SKG16-MF02/05 and related S02 grouped representation work.

### 1.4 Score domains, ordering, and saturation (P p.4)

On n>0, N>0, 0<K<N, the paper's raw score is

$$z=(y-nK/N)/\sqrt{n(K/N)(1-K/N)}.$$

For fixed n and p=K/N, this increases strictly with y. When p varies, ranking by count, conditional frequency, lift or z can disagree. The score describes a difference from a background rate scaled by a binomial variance term. It is not intrinsically a posterior or significance probability. In the nested profile, F=B makes z=0 whenever defined; in the separate profile, rates can match by chance or construction. If n=0, N=0, p=0 or p=1, the literal expression is undefined (including 0/0). Distinguish `EMPTY_FOREGROUND`, `EMPTY_BACKGROUND`, `DEGENERATE_BASELINE`, `SCORED`, `FILTERED`, `TRUNCATED` and `ERROR`. Preserve raw counts even when score undefined. A compatibility adapter may represent a backend's finite fallback or sentinel, but not confuse it with neutral evidence.

The paper's stated sigmoid normalization is underdetermined: tanh(z/2), tanh(z/10), and many other monotone transforms satisfy the qualitative bounded-range description. They do not agree at the 0.5 threshold. For tanh(z/s), threshold 0.5 corresponds to z=s atanh(0.5)=s ln(3)/2. At z=2, s=2 gives about 0.762 and s=10 about 0.197. Thus the paper's blacklist threshold cannot be replicated from the printed formula alone. Strictly monotone transforms preserve ranking before rounding and clipping; threshold membership, ties, and approximate sorting need not be preserved. The source has not specified a calibration map from score to semantic reliability.

T describes a later Solr body using the same standardized-count numerator and denominator, a tiny positive fallback when denominator equals zero, an equally weighted mixture of five helper functions at different offsets/scales, and five-digit rounding. This secondary excerpt neither specifies the helper body completely nor fixes the historical version. Consequently we do not implement or claim an exact replica of the sigmoid. S's documented minimum-popularity sentinel also illustrates why numerical `-Infinity` can mean a filtering outcome rather than strongest negative association. Direct primary-source code and exact tests are still necessary (D01).

### 1.5 Antecedent confidence, figure-level contradiction, and the missing denominator (P p.8)

Let C be the starting consequent extent (the query for the later job), A the conjunction of antecedent extents, and W the next extension. All are scoped to a common B for an association-rule interpretation. Then joint support s=|A∩C|/|B|, confidence c=|A∩C|/|A| if A nonempty. The extended rule must use A′=A∩W both in its numerator and denominator. If the foreground is C∩A, the printed second-branch numerator |P(v_k)∩F| equals |C∩A∩W| for next extension k, but the denominator printed through j=i omits W. Then the printed ratio is c(A′→C)·|A′|/|A|, which is a shrinkage factor times conditional confidence, not the extended conditional itself. If the numerator uses unconditioned C instead, it can include witnesses not satisfying A and even exceed the prefix denominator. No general resolution follows without an indexing and foreground convention. For B={1,2,3,4}, A={1,2}, C={1,3}, W={1}, exact extended confidence=1, prior-denominator ratio=1/2, support=1/4. For unconditioned C={1,2,3}, A={4}, W=C, the ratio with denominator |A| is 3 while correct extended confidence is undefined because A∩W=∅. These are adverse mathematical witnesses, not observed historical code defects.

**New direct figure-level evidence:** Figure 5 labels the middle-column Data Warehouse Developer node with confidence 0.097 and support 207 (support multiplied by one million, per caption). Under one common B and the caption's interpretation, support is 0.000207. The first printed branch divides joint count by |B|, hence returns that support, not 0.097. Rounding to the shown precision cannot explain this difference. Assuming both numbers follow the stated standard definitions and same B, the implied antecedent prevalence is approximately 0.000207/0.097≈0.002134. This is a ratio inferred from displayed values, not a recovered raw count. There is a genuine equation–caption–example discrepancy, but the figure alone cannot establish whether the problem is notation, reporting, different score semantics, or actual Java behavior. Figure 4 (p.7) is an illustrative forward prediction and does not resolve the backward denominator. Table II (p.6) contains sample returned scores but lacks a full scoring-domain manifest; it cannot identify the sigmoid uniquely.

Retain the corrected conditional as a candidate independent mathematical definition, not a silent replacement or an assertion that the authors used it. The confidence of a rule is descriptive for its sampled or enumerated data. It remains distinct from entailment, prospective accuracy and causal effect. No direct comparison of confidence across time strata without declaring a common population and selection process.

## 2. LS9 — Statistical assumptions and independent adversarial examples

### 2.1 Finite-population null versus actual query selection

Under uniform sampling of n distinct documents without replacement from B, exactly K documents in B satisfy the candidate. Then P(Y=j)=choose(K,j)choose(N−K,n−j)/choose(N,n). Its mean np and variance np(1−p)(N−n)/(N−1) differ from the binomial variance unless the sampling fraction is negligible or a degenerate case applies. The factor tends to zero when the foreground fills B. The distribution is valid for the specified null, not merely because a query produces a subset. §8 verifies normalization and first two moments by exact rational PMF summation across N=2..12, n,K=0..N (814 parameter cases). This strengthens Pass 1 MF09's finite check without asserting an empirical null for SKG.

For separate F and B sampled independently, estimating the baseline rate from B induces uncertainty in both rates. Under independent binomial samples with common unknown p, the difference of rates has variance p(1−p)(1/n+1/N); a pooled proportion can be used for a null test subject to assumptions. For overlapping or clustered data the covariance term matters. These are separate statistical models, not alternative source implementations. Treat raw z as a descriptive rank heuristic unless sampling design, dependencies and a target inference are qualified. Multiple candidate testing and post-selection require their own error controls; no universal 0.5 threshold or calibrated epistemic score is adopted.

### 2.2 Stratification: a pooled association can reverse local associations

Construct two strata of repository documents, with foreground F and its complement B\\F. Counts are successes (candidate occurrences) and total documents:

| Stratum | F | B\\F | Local comparison |
|---|---:|---:|---|
| High-frequency | 81/90 | 10/10 | 0.90 < 1.00 |
| Low-frequency | 0/10 | 9/90 | 0.00 < 0.10 |
| Pooled | 81/100 | 19/100 | 0.81 > 0.19 |

Pooled background prevalence is 100/200=0.5; pooled z is +6.2. In high-frequency stratum its background prevalence is 91/100 and in low-frequency stratum 9/100, so local z signs are both negative. The shift comes from different stratum composition. This is an exact synthetic Simpson-reversal witness, not evidence that the authors' dataset exhibits it. Repository analogues include generated versus maintained files, tests versus runtime, branch families, or different scientific subdomains. Include strata in the scope contract where scientifically relevant; do not infer that conditioning on every possible variable is desirable or that a particular adjustment identifies a causal effect.

### 2.3 Distributed count reduction versus score reduction

For pairwise disjoint shards with globally consistent identity and the same query semantics, the raw counts (n,N,y,K) add componentwise by finite additivity. Evaluate a nonlinear score once from the merged counts. Averaging shard-local z values is not a general substitute. Example (n,K,N,y): shard 1=(10,20,40,8), shard 2=(20,10,60,2). Local z≈1.89737 and −0.8; unweighted mean≈0.54868; merged z≈0.39841. Even a simple weighted average is not generally sufficient without an appropriate proof. For overlapping shards, distinct document counting needs exact deduplication or a justified estimator. This matters for branch-level and cross-repository discovery, but does not establish a defect in Solr's distributed implementation. S documents collection and candidate-ranking choices; actual shard merge logic remains uninspected.

### 2.4 Assumption ledger delta

| Assumption | Needed for | Violation response |
|---|---|---|
| Immutable corpus, field/analyzer and identity profile | exact index correspondence, replay | refuse stale receipt; recompute |
| F subset B | common 2×2 table, finite-population null | choose separate-profile bounds, no nested inference |
| Uniform sampling without replacement | hypergeometric calibration | descriptive score only or justify another model |
| Independent trials or samples | binomial / two-sample variance | dependence-aware design required |
| Same rule antecedent in numerator and denominator | association confidence | mark source discrepancy or invalid result |
| Complete candidate enumeration, no pruning | absence conclusion for declared retrieval fragment | partial coverage, not false |
| Disjoint shards and compatible counting unit | exact additive raw-count merge | deduplicate or narrow scope |
| Stable transform, thresholds, ties and ordering | comparable ranking output | pin profile; no score comparability claim |
| Actual source, consumer and query correspondence | semantic conclusion about repository | hypothesis only until checked |

## 3. LS5 — Implementation correspondence matrix

The original artifact described by the paper is a Solr/Lucene request-handler plugin, not identical to the later JSON Facet aggregation interface. The public README uses nested comparison requests, whereas the paper's Table II uses a different request shape. The README describes separate scoring queries and a minimum-popularity filter, and supplied explicit values can influence returned results. Thus the result list is not necessarily the pure mathematical top-k among all terms. R's documented normalized popularity counts also differ from an unqualified raw occurrence count in the text. Do not equate raw count, scaled count, relative rate and score.

The official later S documentation describes relatedness over facet buckets relative to foreground/background query sets, a single-sweep collection path versus per-bucket document-set intersections, a minimum-popularity option, and preliminary sorting/overrequest as a speed/accuracy tradeoff for top buckets. These are useful technical reference points, not an assertion that the historical plugin implements them. A selected backend must prove equivalent observable results for the required fragment, rather than win a benchmark.

| Concern | Mathematical reference | P: article | R/S/T: public documentation | H: historical code verification |
|---|---|---|---|---|
| Inverted/uninverted | P(t), Q(d), dual incidence | Fig.2 p.5 | R describes Solr schema ingestion; S describes facet collection | BLOCKED |
| Typed path | prefix intersection, field/role retained | Fig.3 p.6 and III.D | R nested comparisons; S nested facets | exact composition BLOCKED |
| Scoring domain | NESTED or SEPARATE explicitly | ambiguity in background count p.4 | R independent foreground/background; S disjoint comparison supported | restriction order BLOCKED |
| Raw relatedness | valid z or typed undefined | III.D p.4 | T later excerpt suggests same raw z plus fallback | BLOCKED |
| Normalization | declared transform and rounding | unspecified sigmoid | T mixture and rounding, helper incomplete | BLOCKED |
| Antecedent | conditional with full antecedent denominator | discrepancy p.8/Fig.5 | no accessible definitive implementation | BLOCKED |
| Candidate discovery | enumerate eligible tags and witnesses | III.E | R value overrides/minimum popularity; S preliminary sorting | completeness/order BLOCKED |
| Snapshot and distributed merge | exact counts under identity and profile | IV and V only broad description | S collection options | exact version/cache/shard behavior BLOCKED |
| Domain semantics | occurrence/evidence to typed relation checker | application illustrations | not established by retrieval interface | independent consumer validation PENDING |

### 3.1 Required future verification protocol (D01, not executed)

1. Resolve exact `dsaa2016` ref and commit SHA via read-only source retrieval; capture tree and relevant file hashes, dependency/build manifest and license. No silent switch to master or later Solr. If H cannot be obtained, owner may select a separately versioned modern Solr comparator, without claiming historical replication.
2. Trace request parser, defaults, field analyzers/schema, candidate generation, set operations, depth and nested-query construction, background and foreground scope, normalized counts, scoring and rounding, antecedent/consequent functions, sort/limit/explicit values, filtering and error branches. Identify exact functions and source lines; build a caller-to-result trace.
3. Use one minimal fixture corpus for nested and separate contexts, repeated tokens, phrases across fields, empty scope, degenerate probabilities, negative score with absent edge, prefix shrinkage, ties, explicit values, cutoff and stale snapshot. Compute an independent raw-count oracle; compare actual returned raw fields and scores. Record tolerances and machine-readable statuses. Do not infer an unreturned candidate is absent.
4. Check single-shard versus disjoint shard count aggregation and top-k completeness where selected. For exact top-k, require exhaustive enumeration or certified pruning; do not demand exactness from an explicitly exploratory approximate mode. Score parity alone cannot validate semantic correspondence.
5. Separate `MATCH`, `DIFFERENT_PROFILE`, `SOURCE_FORMULA_DISCREPANCY`, `IMPLEMENTATION_MISMATCH`, `UNDEFINED`, and `NOT_EXECUTED`; preserve actual observation and source locator. Only report implementation mismatch after observing code or runtime behavior under the matched profile. No historical performance replication without the datasets and configuration.

### 3.2 Proposed transfer interface, research only

```
IndexSnapshot + TypedQuery + ContextProfile
    -> CandidateDomainReceipt (query, field, analyzer, snapshot, coverage)
    -> WitnessReceipt (IDs or checkable exact reference; source occurrence links)
    -> CountReceipt (F, B, candidate, n, N, y, K; counting unit)
    -> ScoreReceipt (algorithm/version, raw value, normalization, status)
    -> RankedDiscoveryResult (policy, cutoffs, ordering, unexplored scope)
    -> Hypothesis (candidate relation, context, provenance)
    -> Independent relation/evidence checker
    -> Authorized semantic admission or HOLD
```

The engine should not persist a statistical edge as an authoritative dependency, implication, contradiction or identity edge. The Graph Engine supplies neutral operations, the Semantic Engine interprets context and relation types, and Audit/Supervisor consumers decide what checked evidence warrants. Maintain support lineage and B3 policy boundaries; a low score cannot authorize belief contraction, source deletion or remediation. No specific Solr adapter, graph library, schema or numerical threshold is selected here.

## 4. LS8 — Fact check and experiment evidence

| Claim under examination | Assessment | Basis |
|---|---|---|
| The printed path window expression is necessarily missing a prefix node. | Not supported after type correction; prefix coverage holds. | §1.2 proof and finite oracle |
| The article specifies its exact sigmoid. | Not established. | P p.4 gives qualitative normalization only; later T not historical |
| The first antecedent branch is confidence. | Generally false under conventional association-rule definitions and common B. | P p.8 equation and Fig.5 values |
| All valid scoring domains satisfy nested 2×2 bounds. | False for separate foreground/background. | §1.1 and S/R documented distinction |
| Weighted pairwise projection preserves higher-order joint witness counts. | False. | §1.3 equal Gram witness |
| Local rank is globally exhaustive. | False in general; actual algorithm coverage unverified. | Pass 1 MF11 and S preliminary sorting caveat |
| P's 95% cleansing figure is global accuracy. | Not supported by evaluation design. | V.A p.7 sampled only blacklisted pairs |
| Future root-cause applications establish causality or fault localization accuracy. | Not established. | VI p.9 proposes future work |
| The published code has been reproduced in this pass. | False. | H blocked; E is independent reference only |

### 4.1 Evaluation denominator and uncertainty

P §V.A reports that 500 blacklisted pairs were randomly sampled and a single analyst labelled 475 as unrelated and 25 as related. The estimated precision of the *blacklist* relative to that analyst is 475/500=95%; the false-discovery proportion among blacklisted pairs is 25/500=5%. A Wilson 95% interval computed from that sample under a binomial approximation is about [92.72%,96.59%]. A finite-population or clustered analysis would need its own assumptions; no label noise or inter-annotator uncertainty is included. The study does not report labelling the retained pairs in this evaluation; recall, specificity, overall classification accuracy and F1 cannot be recovered. The reported 78% blacklisting rate is the fraction of proposed co-term pairs filtered, not the recall of unrelated pairs. Source numbers are rounded (2.26 million pairs, 1.77 million removed). No independent test data from the authors is available here. The performance observations of §V remain reported observations without exact independent benchmark reproduction.

The career progression examples (Figs.4–5) are not a held-out prospective prediction experiment in the reported text. They do not quantify future accuracy or causal effect of training/recruiting interventions. The summarization example (Table IV) is a ranked phrase list without a proposition-level preservation benchmark. These limits remain important for S11 transfer: do not generalize corpus frequency into scientific law or code behavior.

## 5. LS2 — Critical inquiry and decision implications

**Question A: Can the original algorithm be reconstructed uniquely from the publication?** No. Raw counts and a standardized statistic are largely reconstructable under declared scope, and the prefix-window identity is provable. The transform, candidate admission and antecedent semantics are not fully determined. The implementation must be consulted before adopting the historical score; a new independently specified score would be a different profile, not a replication.

**Question B: Is a discovery graph lossless enough to serve as the engine's canonical semantic graph?** Only relative to a declared observation/query family and sufficient index representation. Pairwise weighted projection loses joint information; text analysis can lose punctuation, scope and occurrence identity; no general semantics preservation follows. Preserve the source and a typed carrier. Query-time views can be generated on demand without assuming they replace actual semantic relations.

**Question C: Does empirical significance justify admission?** No. Even calibrated evidence about a population is not a logical or causal certificate. The Simpson example, duplication scaling (Pass 1) and partial coverage distinguish statistical rank from correctness. The appropriate role is candidate discovery with independent correspondence and evidence checks. Scientific content requires declared theory, assumptions, units, quantifiers and source lineage; software claims need actual structure/behavior evidence. No automatic score-to-truth promotion.

## 6. Provisional MF deltas (do not allocate repository IDs yet)

All paper-local keys are stable within this supplement. These are candidate statements/proof sketches, not qualified theorems. Do not create duplicates of prior S/PE or SKG records; merge refinements where appropriate. Reviewer unassigned, work QUEUED, engineering admission NONE. Provenance P/E/R/S as above; see exact section locators and replay. Existing MF IDs and backlog routes are provisional from prior verified records, not current GitHub census.

| Local key | Primary type, exact scoped statement / evidence | Parent and proposed dependency | Integration decision |
|---|---|---|---|
| SKG16-MF04-P2 | Proposition refinement: for L≥4, intersection of all contiguous triple windows i=1..L−3 equals prefix intersection through L−1. Proof by index coverage and idempotence; 37,376 finite cases incl L=3 branch. | P III.D p.4; MF04; fixed extents | append qualification to MF04, no new record if already covered |
| SKG16-MF06-P2 | Definition/qualifier: separate F,B allow independently feasible counts; nested lower/upper bounds only under F⊆B. 4,096 set configurations; 2,036 non-nested violate shared bounds. | MF06; P III.D; R/S scope descriptions | refine MF06, preserve both profiles |
| SKG16-MF13 | Counterexample: same N and Gram matrix (incl diagonals) do not determine triple counts. X/Y in §1.3. | REQUIRES MF02; QUALIFIES MF05; S02 grouped carrier | candidate distinct from simple pairwise clique witness; check prior PE overlap |
| SKG16-MF08-P2 | Source observation and formal refinement: printed branch returns joint support under common scope; prefix-denominator extension differs by shrinkage factor, when F=C∩A. Fig.5 first-level score inconsistent with support at shown scale. | P p.8 Fig.5, MF08 | append discrepancy and required code check; not an implementation bug claim |
| SKG16-MF14 | Proposition: positive strictly monotone normalization preserves order before rounding/filtering, not arbitrary numeric threshold membership; example tanh(z/s) with s=2,10. | MF07; P p.4 | qualify transform identity and boundary statuses; no new source transform adopted |
| SKG16-MF09-P2 | Computational result: exact PMF first/second moments for N=2..12, all n,K, 814 cases; valid null only as declared. | MF09 | append evidence; no empirical qualification |
| SKG16-MF15 | Counterexample: pooled association sign can reverse each stratum's sign. §2.2 exact four-group counts. | REQUIRES MF06; RELATED_TO MF09/10; S08 quantitative | preserve scope confounding discriminator, no causal generalization |
| SKG16-MF16 | Proposition/counterexample: raw counts additive across disjoint consistent shards; nonlinear score averaging not generally equivalent. Proof finite disjoint union, numerical witness §2.3. | REQUIRES MF06/07; S02/S05/S11 correspondence | qualify distributed count semantics, not historical Solr fault |
| SKG16-MF17 | Formalization problem: complete candidate generation, scoring and final selection have different domains, and filter sentinel, omitted, undefined and negative must be separately typed. | QUALIFIES MF07/11/12; R/S docs | proposed receipt/coverage requirement, reuse MF-A-0025/0069 if applicable |

No new theorem quota. Four refinements and five possible additional candidate records are proposed (MF13–17); actual allocation depends on deduplication. Evidence of a source discrepancy is not mathematical proof that a source implementation is wrong. Source-specific findings can be recorded in the research report without each receiving a new MF ID.

## 7. Integration and deferred work

| Repository destination (provisional) | Pass 2 delta |
|---|---|
| S06 primary supplemental report | §§1–5, exact discovery profile, formula/figure reconciliation, code evidence matrix; retain Pass 1 and Pass 2 with hashes |
| S02 / S05 | equal-Gram nonidentification, set-domain profiles, merge and observation correspondence |
| S03-I / S04 | retain independent inference and ontology/validation boundaries; no deduction from ranked edges |
| S07 | expression vs extent vs path state identity, snapshot/field/analyzer compatibility |
| S08/B | variance/null distinctions, stratification, no score-to-belief or automatic contraction |
| S09 / S10 | retrieval/selection scope and candidate/checker separation; incomplete discovery cannot establish absence |
| S11 | domain and counting-unit correspondence, temporal/causal and empirical evaluation limits |
| S12 | responsibility and authorization boundary; no extra production ledger or backend competition |
| primary-examination MF register | merge §6 with Pass 1; reconcile exact current sequence, append only genuinely new records |
| MRB / CRB | reassess existing packages; update local D01–D07 rather than invent official OIs |

D01 historical source/implementation correspondence remains BLOCKED; narrow mathematical portions resolved (path windows), antecedent source equation discrepancy strengthened, normalized transform unresolved. D02 retrieval fragment preservation unchanged but weighted projection counterexample strengthens requirement. D03 calibration now has exact finite-population and stratification witnesses; empirical calibration deferred. D04 bounded discovery/coverage strengthened by documented modern Solr tradeoffs; complexity claims and historical execution unverified. D05 domain transfer remains conditional. D06 temporal/causal validity remains unqualified. D07 snapshot and duplicate/merge correspondence now includes disjoint-shard witness. Proposed existing routes MRB-004/006/010, CRB-002/003/004/005 as in Pass 1, verify actual scope before updating. Essential proof/coverage and actual source admission cannot be waived as deferred work. Do not replace approved R5 core corpus or close S06 merely because this supplement is complete. Verify S05 handoff and current S06 plan when repository access returns.

### Stop decision and next pass

The mathematical portion is complete within this declared bounded pass. **Pass 3 is useful only for a defined consumer or when historical source becomes accessible.** Recommended sequence: first perform the missing historical implementation check D01 with a pinned source or owner-authorized independent comparator; then, if selecting SKG-style discovery for S06/S11, run a bounded domain correspondence pilot with known actual software/scientific relationships, candidate coverage, false positives, and checked receipts. An empirical pilot must not be used as a substitute for the missing historical source audit. No mandatory third re-reading of the same PDF; no automatic ongoing work. Source access and current register reconciliation are blocking conditions for historical correspondence and repository integration respectively.

## 8. Executed bounded reference checks and reproducibility

Local Python standard library only, deterministic exhaustive loops, no random seed, no real corpus/backend. Reopened paper and prior report; script below is the actual executed reference after correction of an initial exact-floating-point comparison (`==sqrt(2)` changed to tolerance-aware `isclose`). All final assertions passed. This correction is a test-oracle numerical issue, not a paper or code defect. The direct path membership oracle does not use triple intersections. PMF moment summation is exact rational arithmetic; its theoretical input model is still assumed. No claim of proof by test counts or independent implementation certification. Counts overlap conceptually with earlier work but use newly specified cases; do not sum them as unique research fixtures across passes. The Wilson interval is derived from the reported sample, not raw dataset access.


```python
from itertools import product
from fractions import Fraction as Q
from math import comb, sqrt, isclose
import json

def z(n, k, N, y):
    assert N > 0 and n >= 0 and 0 <= k <= N and 0 <= y <= n
    if n == 0 or k in (0,N): return None
    p=k/N
    return (y-n*p)/sqrt(n*p*(1-p))

out={}
# Triple-window formula, after fixing its argument type. n is total path length.
# Independent oracle: directly check each doc against every prefix term.
paths=0
for length in (3,4,5):
    for nodes in product(range(8), repeat=length):
        if length==3: fg=nodes[0]&nodes[1]
        else:
            fg=7
            for i in range(length-3): fg &= nodes[i]&nodes[i+1]&nodes[i+2]
        expected=sum(1<<d for d in range(3) if all(x&(1<<d) for x in nodes[:-1]))
        assert fg==expected
        assert (fg&nodes[-1])==sum(1<<d for d in range(3) if all(x&(1<<d) for x in nodes))
        paths+=1
out['path_configurations']=paths
# General disjoint/overlapping F,B semantics (D has four documents).
# Each of the 4 docs belongs to any subset of F,B,T, independently.
scope=invalid_shared=0
for F,B,T in product(range(16),repeat=3):
    n,N,k,y=F.bit_count(),B.bit_count(),(B&T).bit_count(),(F&T).bit_count()
    assert 0<=y<=n and 0<=k<=N
    if F&~B==0:
        assert max(0,n+k-N)<=y<=min(n,k)
    elif not max(0,n+k-N)<=y<=min(n,k): invalid_shared+=1
    scope+=1
out['scope_configurations']=scope
out['non_nested_violations_of_shared_table_bounds']=invalid_shared
# Finite-population conditional count null; exact PMF/moments.
h=0
for N in range(2,13):
    for n in range(N+1):
        for k in range(N+1):
            pmf={y:Q(comb(k,y)*comb(N-k,n-y),comb(N,n)) for y in range(max(0,n+k-N),min(n,k)+1)}
            mean=sum(y*p for y,p in pmf.items()); var=sum((y-mean)**2*p for y,p in pmf.items())
            assert sum(pmf.values())==1 and mean==Q(n*k,N)
            assert var==Q(n*k*(N-k)*(N-n),N*N*(N-1))
            h+=1
out['hypergeometric_parameter_cases']=h
# Association antecedent: candidate must restrict denominator AND numerator.
# Four docs A=0b0011, C=0b0101, W=0b0001. Joint count 1.
B=15; A=3; C=5; W=1
joint=(A&C&W).bit_count(); proper=Q(joint,(A&W).bit_count()); prefix=Q(joint,A.bit_count()); support=Q(joint,B.bit_count())
assert (proper,prefix,support)==(1,Q(1,2),Q(1,4))
# Fig.5's displayed values are incompatible if support and confidence use same denominator.
assert abs(.097-207/1_000_000)>.09
# Simpson reversal: each stratum has lower foreground fraction than complement,
# while pooled foreground exceeds complement.
strata=[(81,90,10,10),(0,10,9,90)]
assert all(Q(a,b)<Q(c,d) for a,b,c,d in strata)
a,b,c,d=map(sum,zip(*strata)); assert Q(a,b)>Q(c,d)
out['simpson']={'strata':strata,'pooled':[a,b,c,d]}
# Distributed counts merge: pooled z need not equal mean local z.
s1=(10,20,40,8); s2=(20,10,60,2)
assert all(max(0,n+k-N)<=y<=min(n,k) for n,k,N,y in (s1,s2))
merged=tuple(a+b for a,b in zip(s1,s2)); pooled=z(*merged); mean=(z(*s1)+z(*s2))/2
assert not isclose(pooled,mean)
out['shard_example']={'local':[z(*s1),z(*s2)],'pooled':pooled,'unweighted_average':mean}
# Count identity, degeneracy, and non-nested context counterexample.
assert z(0,2,4,0) is None and z(2,0,4,0) is None and z(2,4,4,2) is None
assert isclose(z(2,1,2,2),sqrt(2)) # separate foreground/background counts valid
# Equal global incidence matrices need not retain document witnesses: row Gram is lossy.
# One corpus has triple and singletons; other has pair-only docs and empty doc.
X=[7,1,2,4]; Y=[3,5,6,0]
G=lambda docs:[[sum(bool(x&(1<<i)) and bool(x&(1<<j)) for x in docs) for j in range(3)] for i in range(3)]
assert G(X)==G(Y) and sum(x==7 for x in X)==1 and sum(x==7 for x in Y)==0
out['gram_counterexample']=G(X)
# Figure-level and experiment metric calculations.
p=475/500; zz=1.95996398454; n=500; den=1+zz**2/n
center=(p+zz**2/(2*n))/den; radius=zz*sqrt(p*(1-p)/n+zz**2/(4*n*n))/den
out['blacklist_precision_wilson_95']=[center-radius,center+radius]
print(json.dumps(out,indent=2))

```

Actual output:

```json
{
  "path_configurations": 37376,
  "scope_configurations": 4096,
  "non_nested_violations_of_shared_table_bounds": 2036,
  "hypergeometric_parameter_cases": 814,
  "simpson": {
    "strata": [
      [
        81,
        90,
        10,
        10
      ],
      [
        0,
        10,
        9,
        90
      ]
    ],
    "pooled": [
      81,
      100,
      19,
      100
    ]
  },
  "shard_example": {
    "local": [
      1.8973665961010275,
      -0.7999999999999998
    ],
    "pooled": 0.3984095364447979,
    "unweighted_average": 0.5486832980505139
  },
  "gram_counterexample": [
    [
      2,
      1,
      1
    ],
    [
      1,
      2,
      1
    ],
    [
      1,
      1,
      2
    ]
  ],
  "blacklist_precision_wilson_95": [
    0.9272318388284532,
    0.9659062547561502
  ]
}

```

**Stop:** Local supplement delivered. Historical code correspondence blocked; no repository writes, production tests, independent qualification or engineering admission.
