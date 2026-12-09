# S06/S11 — SKG16 supplemental research reconciliation (three passes)

**Date:** 2026-12-09. **Disposition:** ACCEPTED_WITHIN_SCOPE for supplemental research synthesis and MF/backlog intake; PARTIAL_ARCHIVE for exact source report preservation. Owner requested reconciliation of all three parts after local research during outage. Repository baseline main 8a83f9d03937130d3eed2a708a0fb57cb4cc5fcc; B3 last recorded core disposition, 80 active PENDING candidates. S05 closure not found in R5/README ledger; S06 is not closed or activated by this supplement. No S00, official OI disposition, production changes, backend selection, or independent mathematical qualification.

## 1. Source and integrity manifest

One paper, not three independent literature sources: Trey Grainger, Khalifeh AlJadda, Mohammed Korayem and Andries Smith, *The Semantic Knowledge Graph: A compact, auto-generated model for real-time traversal and ranking of any relationship within a domain*, IEEE DSAA 2016, pp.420–429, [DOI 10.1109/DSAA.2016.51](https://doi.org/10.1109/DSAA.2016.51); [arXiv 1609.00464v2](https://arxiv.org/abs/1609.00464v2), 5 September 2016, 10-page user-supplied version. PDF SHA-256 0138398fe404c0c6c23ebf2059a22737842b8485e2d980f097596ee7813230c9. Page citations refer to the local PDF, not proceedings pagination. Source identity and hash matched across original reports; no re-registration as core U-series or new mandatory reading. ScholarGPT lookups failed in original passes, public bibliography and technical documentation were used within the stated scope; no successful ScholarGPT research claim. All LS2, LS4, LS5, LS8, LS9 were applied to the supplied source and corresponding research questions. This reconciliation reopens the exact local Markdown originals and replays the embedded code; it is not a fourth reading pass.

| Report | Local SHA-256 | Archive status |
|---|---|---|
| P1: SKG_2016_LS2-LS4-LS5-LS8-LS9_pass1.md (427 lines) | f30c58a4b3340845bb33b58198d810e594955ec36abf6ff48f8d20a9755e9a07 | Exact local original retained; transfer did not match original Git blob caef0bc97b354379ec7e96147d1a9c939830c9ad; subsequent transfer blocked. Full archival copy remains pending; all findings and routing reconciled below. Do not treat this summary as byte-identical P1. |
| [P2: mathematical and implementation correspondence](supplemental-research/SKG16/SKG_2016_LS2-LS4-LS5-LS8-LS9_pass2.md) (386 lines) | 6cc0aef5cdb1651e79424ae0a8309d487eb29fd7a0bbb74371a117ae629d0cc2 | Exact Git blob dd4f3e380992d5c5bdeee5fd073bf00dc8843085 |
| [P3: software and scientific correspondence](supplemental-research/SKG16/SKG_2016_LS2-LS4-LS5-LS8-LS9_pass3.md) (1007 lines) | d526ee9016b4abf2b1df214f3feab66bd9bd1c0eaee47a659d4f21ca9d227983 | Exact Git blob 7808ac229b4dd57a99dae3a70ba2f08c92c50673 |

The exact reports remain separate, immutable historical examinations; this record reconciles their claims and local keys. No source PDF redistribution. P1 archival gap does not waive provenance or replay; later add the exact original under supplemental-research/SKG16/ with hash verification, no rewritten surrogate. Historical CareerBuilder [dsaa2016](https://github.com/careerbuilder/semantic-knowledge-graph/tree/dsaa2016) code not verified, exact sigmoid/antecedent implementation and performance remain unresolved. Later Apache Solr documentation/secondary excerpts in P2 are comparative evidence, not historical-code proof.

## 2. Scope and canonical synthesis (LS4/5)

The paper's central construction is an implicit document incidence carrier. For fixed tagged vocabulary V, document occurrences D, and incidence I, define P(v)={d:(v,d) in I}, Q(d)={v:(v,d) in I}. Either exact complete index direction determines I, while coherence of both indexes does not establish analyzer-to-raw-source fidelity. Query expression, indexed extent, semantic entity, source occurrence and context are distinct identities. Witness set for an edge is W_B(u,v)=P(u)∩P(v)∩B (P1 §§3.1–3.3; source III.B–C, Figs.1–3). Binary M over B gives symmetric overlap counts MM^T; no implied directional meaning, probability, or logical relationship.

For conjunctive path v1..vL, keep ordered query/path context and nested extents F_i=F_(i−1)∩P(vi). P2 §1.2 reconciles source p.4 III.D: after correcting the second argument of g from a posting set to its node, intersection over triple windows i=1..L−3 covers prefix 1..L−1 for L≥4; L=3 uses the pair branch. Final candidate witness F∩P(vL). Inductive intersection identity, nonincreasing cardinality (not strict progress), order-invariant final extent for fixed conjuncts; traversal ranking, admissible successors, explanations, temporal roles may remain ordered. Do not equate extensional cache key with path identity.

Separate candidate-generation domain Q, scoring foreground F, background B and final selection. For n=|F|, N=|B|, y=|F∩P(t)|, K=|B∩P(t)|, only the NESTED profile F⊆B implies max(0,n+K−N)≤y≤min(n,K); SEPARATE profile has independent bounds 0≤y≤n, 0≤K≤N. F={1,2}, B={3,4}, P(t)={1,2,3} gives (n,N,y,K)=(2,2,2,1) and violates the nested bound, without invalid counts. Do not silently intersect scopes to force a desired invariant. Historical domain behavior remains unknown.

Raw relatedness z=(y−np)/sqrt(np(1−p)), p=K/N, defined for n,N>0 and 0<K<N. Directional although overlap symmetric; negative score does not denote explicit negation and zero overlap may preclude a materialized edge even when a score is mathematically defined. Preserve counts and typed EMPTY_FOREGROUND, EMPTY_BACKGROUND, DEGENERATE_BASELINE, FILTERED, TRUNCATED, ERROR, SCORED; do not identify a filtering sentinel with epistemic negation. Strictly increasing transforms preserve pre-rounding order, not common fixed numeric thresholds; tanh(z/2) and tanh(z/10) straddle 0.5 at z=2. Uniform m-fold duplication changes raw z by sqrt(m) while empirical rates stay unchanged. Counts across disjoint, aligned shards add; nonlinear scores cannot generally be averaged to recover pooled z. Count occurrence units and provenance explicitly.

Association rules under a common B: support=|A∩C|/|B|, confidence=|A∩C|/|A| for nonempty A. For conjunction extension W, both numerator and denominator must use A∩W. Source p.8 printed initial branch returns support, not conventional confidence. With Figure 5 Data Warehouse Developer confidence 0.097 and support 207 at million-fold scale, common-denominator support 0.000207 cannot round to 0.097; no attribution of discrepancy to Java without code. Second branch can omit W in denominator, yielding shrinkage factor times confidence if foreground=C∩A; with unconditioned C even ratio>1 possible. P2 §1.5 supplies exact counterexamples. Corrected conditional is a proposed independent definition, not an asserted historical implementation.

Uniform random sampling of n distinct documents without replacement from B with K matches yields hypergeometric Y with E[Y]=np and Var[Y]=np(1−p)(N−n)/(N−1), N>1. A query-selected foreground need not be random or independent; overlapping/separate scope, clustering, multiple comparisons, duplicate sources and small counts demand separate calibration. Simpson reversal is possible: within two strata foreground vs complement rates 90% vs 100% and 0% vs 10%, pooled 81% vs 19% (P2 §2.2); do not infer causal relationships from pooled counts.

## 3. Adverse evidence and meaning boundaries (LS2/8/9)

1. P1 W04–W05: pairwise paths and cliques need not have common joint witness. A={1,2}, B={2,3}, C={1,3} gives each overlap nonempty, triple empty. P2 strengthens: corpora X=(abc,a,b,c) and Y=(ab,ac,bc,empty) both N=4, Gram diagonal 2/off-diagonal 1, but triple counts 1 vs 0. This supports retaining incidence, not rejecting the paper's incidence carrier. A graph may faithfully represent declared binary observations without preserving grouped semantic relations.
2. P1 W06/W07/W10: equal present extents can diverge under updates; AND at document level does not imply ordered phrase; identical endpoint tokens can encode opposite assertion polarity. P3 refines general MF-A-0009: under the fixed token-set analyzer, swapping named import aliases changes call binding but leaves full incidence/ranking equal; F=-kx vs F=+kx same analyzed token sets but different restoring-force predicates. These are counterexamples for that analyzer, not a result about all positional analyzers or original Solr. Preserve binding, operator, context and origin; MF-A-0014 requires actual independent relation-specific evidence.
3. P3 scientific model: ideal restoring force F=-kx, k>0, real x, U(0)=0 gives U=kx²/2 and tangent -dF/dx=k. U=kx² has same dimensions but is wrong for nonzero x; units necessary not sufficient. Removing energy reference permits additive constant without changing derivative, so operation-specific equivalence and premise dependence matter. Frequency omega²=k/m and total force -kx-cv unresolved absent dynamics/total-force premises; do not equate unresolved with false. No actual FEM solution/physical measurement or dynamic software execution proved.
4. P1 W08 and P3: local top-k may omit a valid deeper witness, and even all materialized edges may miss semantically valid targets (no lexical overlap). Rank-to-truth and rank-to-absence both invalid. An independent positive witness can be checked within an incomplete discovery result; complete negative absence requires soundness plus completeness under an exact query universe. A score threshold is neither a proof nor a belief revision policy.
5. P1/P2 source V.A: 475/500 sampled blacklisted pairs judged correctly removed by one analyst, 25 related; 78% removed in author corpus. Conditional estimate .95 (illustrative Wilson interval [.927232,.965906] under independent Bernoulli assumptions), not overall classifier accuracy, recall or precision of retained results. Author V.B career paths and V.C summarization illustrative, no independent prospective or faithful-summary validation. Future root-cause, recommendations, trends, abuse proposals not established causal/diagnostic capability. Historical runtime claims author-reported, not benchmark for our library choices.

## 4. Replay and reconciliation of reported counts

All three embedded main Python scripts re-executed locally on 2026-12-09 using Python 3.13.5, SymPy 1.14.0 for P3, no original backend or real corpus. All return codes 0. Extracted fenced code (one terminal LF) SHA-256 values below; stdout exact for P3 relative to recorded hash, extraction hash differs from original script metadata (P3 reports 94b107c24ba2ae627acce7051ee77ee254877393ee406176d82a006f8277c0b9; exact Markdown blob preserved, do not claim original script bytes independently certified). Counts not additive as independent samples. P2 corrected floating comparison and P3 corrected block binding approximation remain disclosed in originals.

| Pass | Actual bounded replay | Extracted script SHA-256 | stdout SHA-256 |
|---|---|---|---|
| P1 §7 | 256 pair, 4096 triple, 1296 scoped configurations, 10 named controls; z reversal, duplication and exact variance witnesses pass | e0b983b201800cb6aa53dc273f5fed7d5dc892ea8d810dda1e11117a84911581 | 340356219ce84e857ef8bfb7526b3eb26e7eaa8f749b98d3ee189f52b0e70d37 |
| P2 §8 | 37376 paths, 4096 scoring-domain configurations, 814 exact PMF moment cases, further named witnesses pass | 92593a620c9989d59b6fc19247f3b275b8c9d64f1cd00097a5b0efcd3d9ea737 | aad0b9d2aa644513118661c3f57bf879e6395bff8c5ff48ea744c1dd204e7e0e |
| P3 §9 | 24 indexed rows, 16 named target evaluations, two synthetic domains, 13 controls pass | 029252ae9c413dc26db237e729f061d0382343fabfaacd7317f00c846169d647 | 1fcf329f6c778cdbf31ee8f4141e63da9eb3882afb98e26a2d21f7e6ee4bcc24 |

P3 deliberately adverse fixed candidate sets: all-edge 14 proposed/4 verified/7 definite non-witness or refuted/3 unresolved; top3 per domain 6/0/6/0; positive-z 9/0/6/3; complete reference evaluation 16/6/7/3. Verified target coverage 4/6, 0/6, 0/6 respectively. Code finalize and science tangent missed; whole-module code variant recovers missing lexical edge but top3 still zero verified. The manual labels/model and checkers use declared restricted relations; checker independence relative to rank, not independent proof of analyzer, software execution or physical model. Do not estimate real-world performance from adversarial fixtures or count repeated evaluations as independent trials.

## 5. MF crosswalk (all 21 local keys; no duplicate theorem quota)

Read active record standard and existing candidate bodies at pinned main. New records PENDING and proposed dependencies only. Existing 80 records and 452 PE groups retained verbatim; refinement routes are appended cross-references, not promotions/rewrites. Eleven distinct scoped candidates added (MF-A-0081..0091); two local higher-order witnesses consolidated into one record; nine local keys route to existing candidates. Source-specific findings without independent theorem content remain evidence in this report.

| Local key | Destination / action | Rationale and refinement |
|---|---|---|
| MF01 | reuse MF-A-0015/0014 | binary incidence special case; exact dual-index pair equality by definition, raw source correctness separate |
| MF02 | MF-A-0081 new | witness-count Gram identity; distinguish full incidence from projection |
| MF03 | reuse MF-A-0004/0009/0055/0060/0061/0062 | set Boolean extensional substitution only for fixed profile; phrase/order/update counterexamples |
| MF04 | MF-A-0082 new | nested prefix and repaired triple-window identity; P2 refinement incorporated |
| MF05 | MF-A-0083 new combined with MF13 | simple clique witness plus stronger same-Gram collision |
| MF06 | MF-A-0084 new | exact scoped count feasibility; P2 separate-vs-nested refinement |
| MF07 | MF-A-0085 new | directional score and undefinedness/nonedge boundary |
| MF08 | MF-A-0088 new | association confidence and antecedent denominator; figure discrepancy incorporated |
| MF09 | MF-A-0089 new | finite population moments under specified null, P2 814 cases |
| MF10 | MF-A-0086 new | duplication scaling, relate MF-A-0021 |
| MF11 | reuse MF-A-0025/0028/0069 | local pruning witness and P3 missed verified targets; distinct from completeness proof |
| MF12 | reuse MF-A-0014/0038/0023/0024/0070 | association-to-typed hypothesis/admission; P3 binding and premise check refinement |
| MF13 | MF-A-0083 (combined MF05) | same Gram matrix stronger than pairwise existence |
| MF14 | MF-A-0087 new | monotone transform order versus threshold |
| MF15 | MF-A-0090 new | pooled association reversal, contextual scope |
| MF16 | MF-A-0091 new | aligned disjoint shard count additivity vs score average |
| MF17 | reuse MF-A-0025/0069/0014 | separate candidate, scoring, selection domains; explicit filter/cutoff and version; P3 refinement |
| MF18 | reuse MF-A-0009/0014/0061 | concrete lexical-binding collision, not duplicate general factorization |
| MF19 | reuse MF-A-0009/0013/0054 | sign-erasure collision; operation/quantity role |
| MF20 | reuse MF-A-0054/0038/0014 | dimensions-only conformance not model validity; attach exact energy witness |
| MF21 | reuse MF-A-0028/0025/0069 | sound positive vs relation-specific exhaustive absence; no inference from omitted |

## 6. Repository routing and finite R5 boundary

Current R5 S06 core U11 (Corcoran information recovery), AnyBURL and Yang et al. OWA evaluation; scope ≤12 templates, 2 synthetic graphs ≤12 nodes/30 assertions each, body ≤2, ≤24 candidate applications per graph, two rounds. S06 target: bounded recovery vs abductive proposal, grammar/nonvacuity, alternatives/discriminating evidence and explicit negatives vs unlabeled unknown. **SKG16 is supplemental**, not replacement for any of the three cores; its 24 rows and evaluations are separate and do not consume, expand or discharge R5 fixtures. Distinguish logical information recovery (premise entails both results and conjunction recovers premise), abductive explanation under specified consequence/consistency/nonvacuity, and statistical association proposal. None reduces to another by indexing alone. Do not claim S05 completed; normal dependency order S05→S06 remains and S11 must retain its own R5 sources and limits.

| Unit | Intake / focused delta |
|---|---|
| S06 primary | lazy materialization, witness context, rank/coverage, scoped association as hypothesis; integrate after S05 checkpoint and authorized R5 core review |
| S11 cross-reference | P3 software AST/named import binding and scientific equation/quantity/assumption correspondence; actual repository/LaTeX/FEM validation not established |
| S02 | dual incidence, weighted projection counterexamples and exact grouping; do not replace role-labelled incidence carrier |
| S03-I | co-occurrence not consequence, support not logical implication, independent rule and countermodel checking |
| S04 | ontology candidate discovery distinct from formal definition/validation; dimension-compatible formula can fail declared model |
| S05 | operation-relative fiber/commuting correspondence, counted occurrence and shard mapping; no closure |
| S07 | query expression/extent/semantic identity, ordered path, binding and version/update identity |
| S08/B1–B3 | score not credence/truth/sign; contextual reversal, duplication, unsupported vs negative, no automatic contraction |
| S09 | independent retrieval coverage and LLM grounding; no score-to-proof conversion |
| S10 | typed candidate proposal vs symbolic/domain verifier; no algorithm/backend adoption |
| S12 | responsibility, source and authorization gates; no second authority ledger |

Proposed research contract: source snapshot + declared field/analyzer/grammar -> exact incidence/witness receipt -> count receipt (Q/F/B, n,N,y,K, units, scope) -> typed score/selection/coverage receipt -> semantic hypothesis (predicate, endpoints/roles, context, assumptions, source span/identity) -> independent checker (binding, equation, proof or observation as appropriate) -> currentness/evidence eligibility/authority -> authorized admission or HOLD. Keep hypothesis generation, verification, belief maintenance and selection distinct. Preserve unresolved, stale, cutoff and conflict; no unsupported negative/positive promotion. Graph Engine provides neutral operations; Semantic Engine interprets; Audit/Supervisor exercise domain-specific evidence/authority. No production schema or new engine approved.

## 7. Deferred work / termination

All seven local work keys retained; defer work, not validity or essential checks. D01 BLOCKED: pinned historical Java source, normalization/denominator and code-to-formula check (MRB-010/004); mathematical prefix clarified, discrepancy remains. D02 DEFERRED: actual analyzer/phrase/position/grammar mapping, grouped witnesses and source binding (CRB-002/MRB-010). D03 DEFERRED: representative labels, sample unit, rare-count/selection/multiplicity dependence, calibration and confounding (MRB-004; CRB-005 only for calibrated consumer/LLM setting). D04 DEFERRED: exact/certified pruning, actual complexity and resource/coverage tradeoffs (MRB-010/CRB-003, scoped task); no performance competition. D05 PARTIALLY_EXAMINED_WITHIN_SCOPE: synthetic software/spring cases done; real software and scientific extraction and independent evaluation remain CRB-004/MRB-010. D06 DEFERRED: temporal association and causal identification (CRB-003; CRB-004/005 if concrete domain/model task). D07 DEFERRED: snapshot, cache, counting/provenance, invalidation and historical correspondence (MRB-006/010). Activation only on a concrete consumer/owner decision; no official OIs derived from synthetic examples.

All three passes reconciled, no general fourth pass recommended. Pending original P1 byte archive, historical D01, independent MF qualification, actual source/consumer verification and S05 prerequisite. No core S06/S11 closure, CI or production changes. Stop here; preserve owner decision boundary.


## Archive completion and packet-level routing — 2026-12-09

Supersedes only the historical PARTIAL_ARCHIVE and P1-transfer wording above: the original [Pass 1](supplemental-research/SKG16/SKG_2016_LS2-LS4-LS5-LS8-LS9_pass1.md) has now been transferred byte-identically (Git blob caef0bc97b354379ec7e96147d1a9c939830c9ad; local SHA-256 f30c58a4b3340845bb33b58198d810e594955ec36abf6ff48f8d20a9755e9a07). All three original reports are preserved without edits in supplemental-research/SKG16/. The packet-level intake now resides directly in [S02](S02.md), [S03](S03.md), [S03-I](S03-I-Corcoran.md), [S04](S04.md), [S05](S05.md), [S06](S06.md), [S07](S07.md), [S08](S08.md), [S08-B](S08-B-belief-systems.md), [S09](S09.md), [S10](S10.md), [S11](S11.md), [S12](S12.md). Canonical evidence and MF crosswalk stay in this reconciliation; no duplicated math or new MF IDs. All substantive research and qualification limits above remain unchanged. S05/S06 core disposition separate from archive completion.
