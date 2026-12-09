# SKG16 — Pass 3: software and scientific semantic correspondence

**Date:** 2026-12-09. **Modes:** LS2, LS4, LS5, LS8, LS9. **Disposition:** ACCEPTED_WITHIN_SCOPE for the local, deliberately adversarial domain-transfer pilot; historical implementation correspondence remains BLOCKED; current repository reconciliation and independent mathematical qualification remain PENDING. **Engineering admission:** NONE. **Scope:** supplementary intake for S06, with principal cross-reference to S11; not closure of S05, S06, S11 or the R5 programme. No production code or official OI modification.

## 0. Evidence, continuity and scope contract

Primary source: Trey Grainger, Khalifeh AlJadda, Mohammed Korayem and Andries Smith (2016), *The Semantic Knowledge Graph: A compact, auto-generated model for real-time traversal and ranking of any relationship within a domain*, arXiv:1609.00464v2, [DOI 10.1109/DSAA.2016.51](https://doi.org/10.1109/DSAA.2016.51). Exact supplied 10-page PDF, SHA-256 `0138398fe404c0c6c23ebf2059a22737842b8485e2d980f097596ee7813230c9`. Reopened exact uploaded PDF and both previous Markdown reports; page references are one-based PDF page indices. Preserve previous dispositions and records.

| Key | Evidence | Scope / limitation |
|---|---|---|
| P | Supplied paper, especially III.B–E pp.3–5, Fig.2 p.5, Fig.3 p.6, V.A–C pp.6–9, VI p.9 | Index-based discovery, relatedness, association and application claims. Does not supply a software binding oracle, scientific theorem checker or validated causal analysis. |
| P1 | `SKG_2016_LS2-LS4-LS5-LS8-LS9_pass1.md`, SHA-256 `f30c58a4b3340845bb33b58198d810e594955ec36abf6ff48f8d20a9755e9a07` | Conceptual and mathematical examination; SKG16-MF01–12 and D01–07. |
| P2 | `SKG_2016_LS2-LS4-LS5-LS8-LS9_pass2.md`, SHA-256 `6cc0aef5cdb1651e79424ae0a8309d487eb29fd7a0bbb74371a117ae629d0cc2` | Formula and implementation correspondence; MF13–17 and four refinements; historical dsaa2016 source blocked. |
| A | [Python 3.13 AST documentation](https://docs.python.org/3.13/library/ast.html); [Python 3.12 AST documentation](https://docs.python.org/3.12/library/ast.html) | Public search retrieved AST documentation excerpts for Call/Name/Attribute and related nodes (3.12 and general 3.x); execution used installed Python 3.13.5. Does not prove full name resolution. |
| M | [SymPy 1.14 polynomial reference](https://docs.sympy.org/latest/modules/polys/reference.html), [simplification tutorial](https://docs.sympy.org/latest/tutorials/intro-tutorial/simplification.html) | Retrieved indexed documentation excerpts; installed version 1.14.0 used for exact rational polynomial checks. Not a general theorem-proving guarantee. |
| F | OpenStax, *University Physics Volume 1*, [§5.6](https://openstax.org/books/university-physics-volume-1/pages/5-6-common-forces), [§8.1](https://openstax.org/books/university-physics-volume-1/pages/8-1-potential-energy-of-a-system), [Ch.8 key equations](https://openstax.org/books/university-physics-volume-1/pages/8-key-equations) | Public indexed textbook excerpts corroborate restoring-force convention and ideal elastic energy (up to constant), not validation of actual FEM implementation or physical experiment. |
| E | Embedded executable pilot and actual output in §9 | Synthetic source files and controlled claim labels; Python AST and SymPy exact arithmetic; no original Solr execution or real corpus sampling. |

ScholarGPT native lookup of exact arXiv version was attempted and failed internally. No successful scholarly database result or new bibliography count claimed. A narrow public search corroborated AST, polynomial and elementary spring-mechanics concepts; no expanded systematic literature review. Public documentation is context, not replacement for P. The historical implementation is not re-verified in this pass. Prior P2 D01 limitations remain. GitHub integration not attempted here: owner requested a local supplemental record while access was unavailable; current head, S05 checkpoint, exact S06 R5 corpus and fixture limits remain unverified. The previously verified B3 checkpoint with 80 active candidates is historical, not an allocation source. No new repository MF IDs allocated.

The pass is a separately authorized supplement, not an expansion of the approved R5 core fixtures. Design decisions: two small synthetic corpora (12 indexed rows each), eight named target relations per domain, fixed raw relatedness statistic, three selection policies evaluated on the same candidate universe, thirteen named metamorphic/admission controls. No tuning, stochastic selection, empirical generalization, threshold adoption, backend comparison or production dependency. Adversarial data are intentionally constructed to make lexical association diverge from semantic validity; the results are counterexamples to universal claims, not estimates of expected discovery performance. Term/claim mapping is supplied by the experimenter; extraction of that mapping from unrestricted text remains outside scope.

## 1. LS5 — Source-to-consumer structure mapping

P Fig.2(a–c), p.5, exposes a term-document incidence carrier, shared-document edges and dynamically composed nodes. Fig.3(a–c), p.6, distinguishes graph presentation, set representation and underlying term-document links. These support a reusable **candidate discovery view**, provided the underlying indexed occurrence unit, field, analyzer and snapshot are declared. They do not supply an interpretation function from a co-occurrence edge to a domain predicate. In P §V.A, the cleansing evaluation labels blacklisted pairs by search relevance (not truth of assertions); §V.B uses association rules over employment histories; §V.C ranks candidate phrases for summarization. P §VI root-cause analysis is a future application, not a validated causal method. Pass 2's statistical limitations remain unchanged.

Proposed research-only structure (roles, not new packages):

```
source artifacts + exact immutable evidence inventory
    | typed selection, index profile and snapshot
    v
retrieval incidence --> scoped candidate/witness/count/score receipt
    |                         |
    |                         +-- discovery coverage and omissions
    v
relation proposal: typed endpoints + role + scope + assumptions
    |
    +--> software checker: syntax, binding, profile, source span
    +--> science checker: quantity, equation, units, model, countermodel
    |
    v
checked semantic result (verified / refuted universal / unresolved /
                        no static witness / out of profile)
    | exact currentness + checker scope + evidence authority
    v
eligible for review OR HOLD; separate consumer authorization for admission
```

Graph Engine: neutral incidence, intersection, traversal, witness operations. Semantic Engine: relation grammar, context, correspondence and discovery interpretation. Audit Engine: source-level evidence and actual claim/defect/admission policies. Supervisor: scientific model and theory interpretation, assumptions, quantity identities, proof/observation correspondence. The same computational carrier can serve both domains without claiming that the same relation semantics or evidence authorities apply. A retrieval result is not a proof; a proof of a model statement is not a certification of external source correctness. No new graph backend is selected, and graph libraries remain optional computational facilities selected by task relevance, not performance ranking.

## 2. LS4 — Typed semantic objects and observation boundaries

Let D be the indexed finite occurrence collection; P(t) the document posting set for an analyzed token t. Q is the finite supplied candidate target inventory; for this pilot F=P(q) and B=D (NESTED profile). A candidate relation H is a distinct object from the token t that proposes it:

`H=(relation_kind, typed_arguments, source_scope, version, premises, profile)`.

For each candidate t, `n=|F|`, `N=|B|`, `K=|P(t)∩B|`, `y=|F∩P(t)|`. Materialized edge iff y>0, as in P III.C. Rank edges by the raw statistic

`z=(y-nK/N)/sqrt(n(K/N)(1-K/N))`.

This is a reconstruction of P's raw equation, not the historical sigmoid. All initial candidates have defined raw scores. A zero-overlap candidate may have a defined negative score but is not materialized under this declared edge rule. Do not call this a probability, confidence that H is true, calibrated statistical test or logical implication. Do not silently change to Pass 2's SEPARATE profile. Fields here are row-kind metadata only; the toy analyzer lowercases and extracts `[a-z_][a-z_0-9]*`, ignoring punctuation/order and repeated occurrences. It deliberately does not implement Solr or P's positional index. The complete source artifacts remain separate from this lossy index.

Three candidate policies, fixed before interpreting outcomes in the final reference: (i) all nonempty edges with defined score; (ii) first three by decreasing raw z, name order as deterministic display-only tie-break; (iii) all edges with z>0. These are alternative research policies, not production thresholds. The complete eight-target oracle evaluation is a diagnostic ceiling for the fixed inventory, not an actual open-world discovery algorithm. It lets us distinguish missed verified relations from unverified retrieved relations. Exact enumeration over this Q does not imply Q covers the domain. A candidate generator could use additional sources (structural enumeration, symbolic derivation, ontology constraints, LLM hypotheses) and preserve their separate provenance, but must not claim complete discovery merely by unioning them.

### 2.1 Formal correspondence criterion (new reconstruction)

For full source state s, analyzer/projection π(s), and domain predicate R(s), an exact retrieval-only decision rule r with R=r∘π on a declared state family exists iff R is constant on each π-fiber. Necessity: equal π implies equal r output. Sufficiency: define r on the image using any representative; fiber invariance makes it well-defined. This is an instance of the earlier fiber/congruence foundation (historical MF-A-0009, MF-A-0055/0061 and SKG16-MF03), not a new general theorem. Pass 3 supplies two new **domain witnesses** that refute fiber invariance for the chosen analyzer. Even complete posting sets and exactly equal scores cannot distinguish the competing states. This does not refute a positional or otherwise richer representation that preserves the discriminating source structure. It refutes promotion of this specific projected observation to a complete semantic predicate.

### 2.2 Domain status vocabulary

| Status | Licensed conclusion |
|---|---|
| VERIFIED | The precise candidate relation is witnessed or derived under the specified checker model, not necessarily actual execution or external truth. |
| NO_STATIC_WITNESS | Complete inspection within the tiny direct named-import call grammar found no such witness. Does not refute runtime invocation, transitive dependency or other relations. |
| REFUTED_UNIVERSAL | A checked countermodel defeats the candidate universally quantified formula in the stated model. Does not assert its negation at every point. |
| UNRESOLVED | The named target binding or additional scientific assumption is not determined; no promotion to verified or false. |
| HOLD | Active admission refused because of scope, stale result, insufficient coverage/authority or an unverified relation. Not a truth value. |
| ELIGIBLE_FOR_REVIEW | Scoped checks pass in an illustrative gate; not authorized mutation or acceptance. |

The pilot gate's completeness flag refers to the **domain check** for the requested relation, not completeness of the statistical candidate generator. A sound checked positive witness can remain a positive witness even if other candidates were omitted. By contrast, an absence claim requires exact coverage of the relation-specific search space. This refines MF12/MF17 and prior B1/B2 coverage obligations; do not use the fixture statuses to override actual repository enum contracts.

## 3. LS8 — Software reference experiment

### 3.1 Declared relation and independent evidence

Relation: `HAS_DIRECT_NAMED_IMPORT_CALL(solve, support.target)` in a fixed synthetic Python module and companion `support.py`. This is an occurrence-level syntactic/binding claim, not a guarantee that control reaches a call, an actual observed trace, a transitive dependency or a semantic equivalence of function bodies. `support.py` defines assemble, validate, finalize, mesh, cache, debug, legacy as simple functions. The query code is:

```python
from support import assemble, validate as check, finalize as done, mesh

def solve(x, callback):
    """solve cache debug legacy callback; no claim of calls."""
    y = assemble(x)
    check(y)
    callback(y)
    return done(y)
```

The primary index contains C01 (function body including header and docstring), C02 (imports), and ten synthetic commentary rows C03–C12. The support module is admitted into the checker inventory, not indexed as one of these 12 rows. This distinction is intentional. The index is not claimed complete for all source semantics. The full corpus literals are in §9. Candidate target names are known before ranking. `callback` is a proposed call target identity requiring resolution, not a known canonical support function. The independent manual expected labels are checked against an AST-based syntactic witness oracle, with actual source spans and alias mapping. This oracle does not consume the ranking or its scores. Both rely on deliberately authored fixtures; there is no external human labelling or independently implemented Python interpreter.

The fixture grammar allows a unique `solve` definition, explicitly declared `support` imports, simple assignments and bare-name calls with name arguments; no arbitrary import mechanism, decorators, nested scopes, loops, method dispatch, monkey patching, dynamic execution, or interprocedural analysis. Any assignment to a name in the function is conservatively considered a local binding across the entire block; locally bound/parameter calls are unresolved. The oracle checks source declarations, not whether Python's actual module loader resolves a particular installed package. The source parser is not a general call-graph algorithm. Out-of-profile code must remain unresolved or be rejected, never approximated as absence. The specific call sites in the base fixture are lines 4 (`assemble(x)`), 5 (`check(y)` → validate), 7 (`done(y)` → finalize); line 6 (`callback(y)`) is unresolved.

### 3.2 Results and discriminatory witnesses

The raw counts and labels are in the executed result table below. Note that validate's candidate edge is supported lexically by a commentary row, not by the actual alias call occurrence. This distinguishes an index witness from a witness of the domain predicate even when the hypothesis is independently verified. `finalize` is absent from the foreground because the function uses `done` and imports are a separate indexed row. The static checker verifies its call nevertheless. A zero-overlap result cannot establish its absence.

**Controlled same-incidence counterexample.** Replace `finalize as done, mesh` in the import declaration with `mesh as done, finalize`. Under the declared analyzer, both imports produce identical token sets, all other rows are unchanged, and the entire discovery table (counts, witnesses and raw scores) is identical. But the `done(y)` call now resolves to mesh rather than finalize. The complete posting relation for the indexed vocabulary is identical, so no function of this incidence alone can distinguish the two source-level call predicates. A positional parser with binding information is not constrained by this loss; the result is specifically about the chosen analyzer/representation.

**Granularity.** Replacing C01/C02 by one whole-module indexed row recovers a lexical edge for finalize, while the semantic checker and actual source are unchanged. The comparison changes N and background rates; it is not a controlled estimate of a single granularity effect on a real dataset. It nevertheless demonstrates an exact retrieval omission recoverable by preserving grouped context. Top-three still returns no verified target. No single document boundary is asserted universally preferable.

**Duplication.** Adding C13/C14 as distinct copies of a commentary row changes raw scores but not the source predicate. Do not count generated docs, copied notes, repeated CI logs or snapshots as independent corroboration. A counting unit policy is mandatory. 

**Binding and currentness.** Changing the real source from `return done(y)` to `return y` removes the finalize static witness. Local shadowing of `done`, including an assignment after a call, prevents claiming an imported target. This intentionally respects the distinction between lexical binding and execution order; it does not execute a potential unbound-local call. A source hash and profile/scope identity in the illustrative gate refuse a stale result; unchanged unrelated evidence is not thereby disproved. Full actual incremental correctness, dependency invalidation and dynamic behavior remain D05/D07.

## 4. LS8 — Scientific reference experiment

### 4.1 Model and explicit assumptions

The scientific example is a one-dimensional ideal linear spring (a small model relevant to elementary FEM verification, not a finite-element solver). Let x be signed displacement relative to equilibrium, k>0 stiffness, F the restoring force (not externally applied balancing force), U elastic potential with reference U(0)=0. Stipulate F=-kx and U=kx²/2. The independent checking layer uses these explicit premises, not a frequency of text. P01 encodes this model in the synthetic corpus; the experimenter binds source text to the symbolic representation. The OpenStax references corroborate the conventional ideal model and its reference-energy freedom. Neither source nor experiment establishes applicability to a real nonlinear, hysteretic, dynamic or dissipative spring. Additional dimension declarations: [k]=M T^-2, [x]=L, [F]=M L T^-2, [U]=M L² T^-2; for extensions, m>0 mass, omega inverse time, c mass/time, v length/time, Ftotal force. No equation of motion or total-force premise is stipulated, so omega and Ftotal remain free subject to these declarations. Physical unit conversion factors and reference frames are not modeled.

A named label is a supplied handle for a typed formula, not a proof or a general text-to-formula extraction. Indexed P01 plus eleven deliberately mixed note rows, including discussions of misleading candidates, provide lexical evidence; the corpus does not assert every note as accepted truth. The checker independently substitutes the declared formulas, constructs a rational polynomial residual, verifies dimensional compatibility, and either establishes a zero polynomial or checks an exact countermodel. For underdetermined cases both satisfying and violating models are exhibited. The oracle uses installed SymPy exact algebra within this small expression family; it is not a validated general CAS or a proof-certificate checker for arbitrary expressions.

| Candidate handle | Precise proposed relation | Scoped verdict and justification |
|---|---|---|
| restoring | F=-kx | VERIFIED, stipulated premise. |
| energy | U=kx²/2 | VERIFIED, stipulated reference-bound premise. |
| tangent | -dF/dx=k (k fixed) | VERIFIED, symbolic derivative of stipulated force, not an assumed textual co-occurrence. |
| positive_force | F=+kx | REFUTED_UNIVERSAL, residual -2kx; k=2,x=3 gives -12. Valid positive sign would require a different force role or convention. |
| energy_double | U=kx² | REFUTED_UNIVERSAL, residual -kx²/2; same example gives -9. Units match, factor is wrong. |
| frequency | omega²=k/m | UNRESOLVED; with m=2,k=2, omega=1 satisfies and omega=2 violates. Additional free-oscillation dynamics needed. |
| damping | Ftotal=-kx-cv | UNRESOLVED; k=2,x=3,c=1,v=1, Ftotal=-7 satisfies, Ftotal=0 violates. Total-force model not given. |
| zero_force | F=0 for all x | REFUTED_UNIVERSAL; k=2,x=3 gives -6; x=0 is an allowed satisfying point. |

The domain for universal formulas includes all real x and positive k,m, so the explicit violating examples are admissible. The frequency denominator m is nonzero by assumption, not by symbolic convenience. Exact polynomial identity of the derived residual on this domain is sufficient for an identity; a nonzero residual is paired with an admissible countermodel rather than relying on a failed simplification. The two underdetermined cases are not classified as universally true/false because the intended query is whether the extra relation is determined by the ideal spring model; the displayed countermodels also defeat unconditional universal assertion of those extra relations. This explicit status policy distinguishes refusal to add a law from asserting its pointwise contrary. Independent mathematical qualification remains pending.

### 4.2 Scientific discriminatory witnesses

- The tangent relation is absent from all six spring-foreground rows but follows from the admitted equation. It is a derived hypothesis inaccessible to this materialization rule unless another candidate channel proposes it. Neither co-occurrence nor a complete search of it is deductive closure.
- Wrong signs and coefficients can be frequently discussed. All of the three highest ranked proposals in the toy corpus are refuted universal formulas; no inference about real corpus error rates follows.
- Dimensional analysis rejects U=kx but accepts the dimensions of U=kx². The latter is still not the stipulated model. A necessary condition is not generally sufficient for semantic validity. Dimension equality must be paired with quantity role, model, algebra and scope.
- If the zero-reference condition is removed, U=kx²/2+C has the same restoring force for any constant C (with energy units). The absolute-energy assertion is then underdetermined; the force/energy derivative relation survives. This is assumption-sensitive entailment, not a contradiction or reason to delete evidence. Reuse B2/B3 support and revision separation.
- **Equal-incidence sign counterexample.** Change P01 from `F = -k*x` to `F = +k*x`. The declared tokenizer drops both signs; the indexed vocabulary postings and entire discovery table are identical. The alternative stipulation (not the ideal restoring-force model) has residual F+kx=2kx, nonzero at k=2,x=3. Thus the source interpretation is distinguishable although the observation is identical. Do not silently repair a source equation or label the two equivalent based on a lexical score. This witness concerns signed algebraic expression preservation, not an assertion that a real positional Solr analyzer necessarily erases sign.
- The checker also verifies `-dU/dx=F` under the fixed model; an equation transformation supplies a different kind of reason than statistical repetition. This relation can be routed to a candidate derivation record with premise identities. Actual scientific adequacy requires checking source meaning, assumptions, experimental/model validation and units beyond this ideal fixture.

## 5. LS8 — Comparative results (executed, not author replication)

Each domain has 12 baseline indexed occurrences and eight target evaluations. The following table uses the exact executed raw counts and ranks. Negative raw scores with y>0 remain materialized edges, even when a positive-score selection policy excludes them. The score does not encode the checked verdict.


### Software candidate table

| Target | N | n | K | y | z (rounded) | Lexical witnesses | Domain verdict |
|---|---:|---:|---:|---:|---:|---|---|
| cache | 12 | 5 | 5 | 5 | 2.646 | C01, C03, C04, C05, C06 | NO_STATIC_WITNESS |
| debug | 12 | 5 | 4 | 4 | 2.214 | C01, C03, C04, C05 | NO_STATIC_WITNESS |
| legacy | 12 | 5 | 3 | 3 | 1.807 | C01, C03, C06 | NO_STATIC_WITNESS |
| callback | 12 | 5 | 1 | 1 | 0.944 | C01 | UNRESOLVED |
| validate | 12 | 5 | 4 | 1 | -0.632 | C04 | VERIFIED |
| assemble | 12 | 5 | 5 | 1 | -0.983 | C01 | VERIFIED |
| mesh | 12 | 5 | 5 | 1 | -0.983 | C05 | NO_STATIC_WITNESS |
| finalize | 12 | 5 | 4 | 0 | -1.581 | none | VERIFIED |

### Science candidate table

| Target | N | n | K | y | z (rounded) | Lexical witnesses | Domain verdict |
|---|---:|---:|---:|---:|---:|---|---|
| positive_force | 12 | 6 | 4 | 4 | 1.732 | P02, P03, P04, P05 | REFUTED_UNIVERSAL |
| energy_double | 12 | 6 | 3 | 3 | 1.414 | P02, P03, P05 | REFUTED_UNIVERSAL |
| zero_force | 12 | 6 | 1 | 1 | 0.739 | P04 | REFUTED_UNIVERSAL |
| damping | 12 | 6 | 3 | 2 | 0.471 | P03, P06 | UNRESOLVED |
| frequency | 12 | 6 | 3 | 2 | 0.471 | P02, P04 | UNRESOLVED |
| restoring | 12 | 6 | 5 | 2 | -0.414 | P01, P06 | VERIFIED |
| energy | 12 | 6 | 6 | 2 | -0.816 | P01, P06 | VERIFIED |
| tangent | 12 | 6 | 4 | 0 | -1.732 | none | VERIFIED |

### Policy comparison

| Domain / policy | Proposed | Verified | Nonverified | Unresolved (subset of nonverified) | Verified not retrieved |
|---|---:|---:|---:|---:|---|
| software / all_edges | 7 | 2 | 5 | 1 | finalize |
| software / top3 | 3 | 0 | 3 | 0 | assemble, finalize, validate |
| software / positive_z | 4 | 0 | 4 | 1 | assemble, finalize, validate |
| science / all_edges | 7 | 2 | 5 | 2 | tangent |
| science / top3 | 3 | 0 | 3 | 0 | energy, restoring, tangent |
| science / positive_z | 5 | 0 | 5 | 2 | energy, restoring, tangent |

Of the six verified target instances (three per domain), full materialized-edge discovery retrieves four (2/3 in each domain); two are missed because they have no foreground overlap. Four of fourteen full-edge proposals are verified (2/7 each); the other ten include seven definite scoped non-witness/refuted-universal results and three unresolved targets. Do not report all ten as false positives. Top-three retrieval per domain returns six total proposals and zero verified; all six are definite scoped non-witness/refuted-universal results. Positive-z selection retrieves nine total proposals (4 code, 5 science), zero verified; six definite scoped non-witness/refuted-universal and three unresolved. These ratios are verified yield and reference-set coverage over a deliberately fixed, constructed universe, not calibrated precision/recall for software or physics in general. In particular, treating `UNRESOLVED` as false would confound epistemic status and binary classification. Evaluating all 16 candidate relations independently produces six verified, seven definite scoped non-witness/refuted-universal, and three unresolved. The independent check can be expensive or incomplete on real domains; this experiment does not demonstrate scalability.

Whole-module variant: all eight code targets materialize and all three verified targets are retrieved; top-three still verifies zero. Two added duplicate commentary occurrences leave the candidate labels and selection counts unchanged, while at least one raw score changes. The equality of full discovery tables under the alias permutation and sign change was asserted exactly. All thirteen named controls passed; these are perturbations of the same fixtures, not thirteen independently sampled corpora. The metric output is recorded in §9.

### Fact-check matrix

| Claim | Scope-correct assessment |
|---|---|
| SKG edges materialize from shared documents. | Source-supported (P III.C and Fig.2), reproduced as set operation only. |
| Co-occurrence alone identifies a code dependency or a scientific law. | Refuted for this analyzer by same-incidence domain witnesses. |
| A verified relation must co-occur lexically. | Refuted by finalize and tangent in the chosen index. |
| A high association score can be treated as truth or proof confidence. | Not licensed; controlled decoys dominate ranking. |
| Correct units establish a correct physical formula. | False; energy_double has correct dimensions and an exact countermodel. |
| A failed symbolic proof establishes falsehood. | False; unresolved frequency/damping have satisfying and violating models. |
| All retrieved evidence occurrences are witnesses of the proposed relation. | False; lexical validate witness is not the call-site witness. |
| Top-ranked relationships cover all verifiable findings. | Refuted within the declared fixed candidate universe; not a claim about average empirical recall. |
| The pilot reproduces the CareerBuilder implementation or establishes actual repository quality. | False; no original implementation, real repository run, real source-corpus benchmark or deployment. |

## 6. LS9 — Assumption and failure ledger

| Key | Required assumption or scope | Consequence if violated / treatment |
|---|---|---|
| A1 | Fixed indexed occurrence inventory, unique document IDs, exact snapshot | Recompute/hold on changed inventory; do not silently combine branches or stale revisions. |
| A2 | Declared analyzer, granularity, token vocabulary, finite candidate universe | Counts and coverage relative to these choices only; equality of postings cannot establish semantic identity. |
| A3 | Fixed nested foreground/background and defined score | Undefined/omitted separate from negative; no empirical null or calibration claim. |
| A4 | Manually supplied mapping from token to typed candidate | Discovery of arbitrary new predicates not tested; erroneous mapping is a correspondence failure. |
| A5 | Software profile: admitted local modules and imports, bare-name syntax, no dynamic binding mechanism | Unknown or out-of-profile rather than absence; full Python name resolution/control-flow/data-flow deferred. |
| A6 | Actual checker source and index source bound to declared profiles, but not necessarily identical inventories | Distinguish index witness from domain witness; evidence from wrong version/scope invalid for active claim. |
| A7 | Scientific variable roles, signed displacement, stiffness fixed during derivative, k>0, ideal linear law, reference U(0)=0 | Opposite sign convention, nonlinear/dynamic laws or energy gauge require different model; no silent transfer. |
| A8 | Exact rational symbolic fragment, m>0 when denominator occurs, dimensional declarations | Unsupported expressions/undefined values held; arbitrary CAS equality and solver status not proof. |
| A9 | Nonverified classification includes unresolved, not necessarily false | Separate verified yield, scoped negative and unresolved; no binary accuracy from missing labels. |
| A10 | Authority and evidence correspondence independently established for admission | Checked hypothesis only eligible for review; no automatic remediation, belief revision or scientific assertion. |
| A11 | Constructed adversarial examples and no representative sampling | No external validity, latency, recall, precision, calibration, empirical comparison or performance extrapolation. |

## 7. LS2 — Critical inquiry and architectural decisions

**A. What can a discovery algorithm be expected to recover?** P's dynamical materialization provides an efficient conceptual route for finding associated entities, but the relevant observation family must be specified. The alias/sign witnesses show the exact logical boundary: if the target predicate is not invariant on observation fibers, no re-ranking of the same observations resolves the missing distinction. More graph traversal, larger LLM context or a more complicated score cannot recover information that is not represented unless new evidence or assumptions enter. The remedy is not automatically a larger graph; preserve sufficient source structure for the question and support multiple candidate channels. S06 discovery should explicitly track the universe searched and conditional completeness. S05 correspondence should record which queries commute through each representation, not a global claim of losslessness.

**B. How should candidate verification interact with discovery?** Avoid using the same association signal to generate and validate its own hypothesis. A lexical receipt answers whether a document matches a query; a semantic receipt answers whether a particular relation holds under a declared model. In the code fixture, the checker sees the actual source binding. In the spring fixture, the checker uses a stipulated mathematical model and counterexamples. Neither oracle relies on score. However, both fixtures and expected labels were authored by the same investigator; they are methodologically distinct checks, not independent scientific replication. A later real evaluation needs independently labelled target relations or a separately qualified reference checker, exact source lineage and separation of training/tuning from evaluation. Verification must validate encoding/source correspondence as well as the symbolic result. No LLM consensus or solver self-report is a substitute.

**C. How can discovery become useful without acquiring authority?** Use a proposal union with a typed queue: lexical candidates, structural candidates, model-derived candidates and optional LLM suggestions retain distinct origin IDs and evidence. Deduplicate only by a declared relation-specific identity, never by equivalent token extent alone. Each proposal can be ranked for investigation by cost/relevance under declared policy, not promoted to belief by rank. Verify actual source occurrence and interpretation; preserve countermodels and conditionality; ask for additional evidence if underdetermined. A verified positive need not await exhaustive search for all other positives; a completeness/absence claim does. Preserve old receipts when a source changes, invalidate only within appropriate currentness rules, and require independent authority before state changes. This reuses B1/B2/B3 and previous graph/proof separation rather than creating an additional epistemic ledger.

### 7.1 Proposed pilot admission contract (not implemented)

```
DiscoveryReceipt = (index_snapshot, analyzer_profile, query, Q, F, B,
                    witnesses, counts, score_version, coverage, stop_reason)
Hypothesis = (typed_relation, endpoint_occurrences, model_scope,
              assumption_ids, candidate_origin, DiscoveryReceipt?)
DomainReceipt = (hypothesis_id, source_manifest, checker_profile,
                 exact_status, source_spans_or_formula_witness,
                 proof_or_countermodel, verification_coverage, limitations)
ReviewGate = (current source/scope/profile match, independently checked domain
              evidence, authority policy, conflict/defeater state)
```

Questions not addressed by the small gate (real receipt signature/format, adversarial receipt integrity, conflict detection, trust in source extraction, source completeness, independent proof checking, actual consumer integration) remain pending. The fixture `ELIGIBLE_FOR_REVIEW` is deliberately weaker than ACCEPTED. A stale receipt can still be evidence about the old snapshot but must not be applied silently to the new one. Search incompleteness must not be encoded as negative evidence. In scientific content, parameter units, assumptions, quantifiers, coordinate/reference conventions and equation occurrence need first-class records; source text may support a model description without proving physical adequacy. In software, static dependency, dynamic call observation, data-flow, behavior and causal root cause are distinct relations with different checking contracts.

## 8. Provisional MF delta and repository integration

All records below are PENDING independent qualification, version 1/date 2026-12-09 (refinements append versioned notes to existing paper-local records), reviewer unassigned, work QUEUED, engineering admission NONE. Mathematical statements and counterexamples are reconstructions, not claims of novelty or verified repository correspondence. Reconcile with actual MF register on current main; do not allocate a numeric MF-A ID using the historical count. If already covered, attach witness and qualification to the existing record instead of duplicating it.

| Paper-local key | Primary type / exact statement or formalization question | Evidence, proposed dependencies and next task |
|---|---|---|
| SKG16-MF18 | Counterexample: under the stated token-set analyzer, equal full incidence does not determine the direct named-import call relation. Two fixed source states differ only by alias binding; their postings and discovery tables agree, but `HAS_DIRECT_NAMED_IMPORT_CALL(solve,support.finalize)` differs. | §3.2 executed alias swap. QUALIFIES MF03/MF13; RELATED_TO historical MF-A-0009/0061. Need real AST/binding profile, actual extraction correspondence and origin-aware source snapshots. Do not duplicate general fiber criterion. |
| SKG16-MF19 | Counterexample: erasing operator sign may preserve every token posting while changing interpreted equation content. Two texts F=-kx and F=+kx give identical incidence under the chosen analyzer; their stipulated mathematical interpretations differ at admissible nonzero x. | §4.2 exact residual and analyzer test. QUALIFIES MF03/MF12; relates to S05/S07/S11. Preserve equation AST and binding/quantity role; no general claim about original Solr analyzer. |
| SKG16-MF20 | Counterexample / qualification: dimensional compatibility does not imply equality under a declared physical model. U=kx² and U=kx²/2 share M L² T^-2 but differ for k>0,x≠0. | §4.1–2; exact residual -kx²/2, counterexample -9. REQUIRES declared dimensional algebra and ideal model, RELATED_TO conditional validity/evidence distinction (MF-A-0038 historical). Future actual unit/quantity/profile correspondence required. |
| SKG16-MF21 | Formalization problem: a complete positive witness check and exhaustive negative/absence check have different coverage obligations. Given candidate H, its verifier may prove H with a sound witness even if discovery is incomplete; a universal absence claim requires independent relation-specific completeness. | Code finalize and science tangent outside materialized edges; gate in §9. QUALIFIES MF11/12/17; reuse MF-A-0025/0069 and other existing scoped-coverage records; likely refinement rather than separate repository ID. Need real consumer receipt/status contract. |
| SKG16-MF12-P3 | Engineering correspondence refinement: equal retrieval witnesses or scores do not certify equal source predicate; record discovery evidence and domain evidence separately. Domain verdict, source currentness and authority are independent admission dimensions. | §2/3/4/7; REQUIRES MF18/19 or matched richer representation and independent domain checker. Append to MF12; not a universal source claim. |
| SKG16-MF11-P3 / MF17-P3 | Computational refinement: fixed Q of 8 per domain, all-edge policies miss one verified target each; top-3 and positive-z policies recover none of the six verified target instances. | §5 and §9; qualify as adverse fixture only, not expected performance or global precision. Explicit nonverified vs unresolved counts. |

Additional proof obligation (reuse, not new MF ID): removing a reference-energy assumption permits additive constant C without changing derivative. Formalize premise-sensitive equivalence for the declared operation (derivative versus absolute energy); relate to existing operation-relative equivalence and belief-maintenance work. No assumption that same derivative implies same physical model, because domain and boundary conditions must also agree.

### Integration routing (provisional)

| Existing research destination | Focused delta, not automatic milestone change |
|---|---|
| S06 primary | §2, §3–5, §7: discoverability vs verification, ranking omission, typed proposal union, no rank-to-truth promotion; link all three supplements. |
| S11 principal cross-reference | Software AST/name-binding and scientific quantity/equation/assumption witnesses; pilot fixture, explicit semantic relation contracts. No universal software/scientific transfer. |
| S02 / S05 | Same-incidence counterexamples; exact observation-relative correspondence, preserve grouped witness and source expression. No replacement of accepted graph encoding. |
| S03-I / S04 | Derivation and constraint semantics distinct from discovery. Dimension compatibility necessary not sufficient for model identity. |
| S07 | Alias/import binding, sign and context identity; equal current extent not equivalent operation or source occurrence. |
| S08/B1–B3 | Unknown/refuted/negative evidence distinctions, premise and reference sensitivity, versioned receipts; no automatic contraction. |
| S09 / S10 | Candidate proposer vs verifier; independently grounded sources and source/model correspondence; no new model training or LLM benchmark. |
| S12 | Responsibility separation and scoped receipt compatibility; no added production engine/registry. |
| Existing MF registers and MRB/CRB | Reconcile local MF18–21 and refinements; preserve prior 17 local candidates and all historical records; check existing types/IDs and dependencies before append. |

### Deferred work reconciliation

- D05 (domain transfer): **PARTIALLY EXAMINED_WITHIN_SCOPE** for the two synthetic controlled profiles; real code and scientific consumers, robust parsing/binding/units, extraction fidelity, formal proof/observation correspondence and independent evaluation remain DEFERRED_WITH_REASON. Proposed existing routes CRB-003/004, MRB-010; inspect live scopes before assigning.
- D02: strengthen observation-fiber qualification with alias and sign witnesses. Real positional/analyzer, expression and query fragment preservation unresolved (CRB-002/MRB-010).
- D03: no empirical calibration or representative labelled corpus. If a statistical score becomes decision-relevant, define target and sampling unit, independently label both selected and nonselected items, separate unknown, estimate coverage and uncertainty, handle clusters/duplicates and context confounding (MRB-004/CRB-005).
- D04: top-k omissions demonstrated; bounded discovery algorithms, certified pruning and resource/cost tradeoffs remain subject to selected consumer. No speed competition.
- D07: source/scope/version and duplicate controls illustrated, not actual cache invalidation or historical maintenance proof (MRB-006/010).
- D01 historical dsaa2016 implementation and D06 temporal/causal questions remain unresolved as in Pass 2. No inference of root cause from lexical or algebraic association. Do not create an official OI based on these synthetic defects.

**Integration protocol when owner requests:** retrieve current main, current source register and R5/S05/S06/S11 ledgers; deduplicate paper by title/DOI/arXiv/hash. Preserve exact three supplements and local IDs, using actual naming conventions. Link source supplement to approved scope without altering approved core or fixture caps. Reconcile active MF candidate IDs and historical 452-group archive as actually present (do not rely on stale counts); append distinct candidate/qualification records and route deferred items to existing packages. Verify old records unchanged, links, IDs, file hashes and commit; no production code or official OI changes unless separately requested. Stop after verified documentation submission.

## 9. Reproducibility and evidence record

Executed local Python 3.13.5, SymPy 1.14.0, standard library. No network, seed, LLM calls or execution of fixture Python source; AST parsing only. The exact corpus literals, manual reference labels, checker, scoring and controls below are the final executed script. In the initial reference a local-binding approximation was sequential; it was corrected to conservatively classify assignments across the whole function block, and a late-assignment discriminator added. That is a correction to our fixture checker, not a defect in the paper or Python. The final script also checks existence of declared synthetic support functions and scope/profile/content identity. The direct row scan and posting-set intersections share the specified tokenizer: this tests intersection correspondence, not independent analyzer correctness. The model checker and manual labels share the deliberately stipulated premises; no independent implementation proof. Score rounding in the report is display-only; actual script sorts raw floats. The final assertions passed. The experiment includes sixteen baseline target evaluations, six policy summaries on those same targets, two code index variants, and thirteen named controls (not independent random samples). No arbitrary code or untrusted input was executed.

Replay: save the Python block exactly (UTF-8, LF, final newline) as `skg3_replay.py` in a research-only temporary folder with SymPy 1.14.0 available, then `python skg3_replay.py`. Script SHA-256 `94b107c24ba2ae627acce7051ee77ee254877393ee406176d82a006f8277c0b9`; actual stdout JSON SHA-256 `1fcf329f6c778cdbf31ee8f4141e63da9eb3882afb98e26a2d21f7e6ee4bcc24`. Different runtime versions may change serialization or float formatting; compare semantic values and use tolerances for score floats. No dependence on source-code retrieval or historical implementation.

```python
import ast, re, math, json, sys
from collections import Counter
from hashlib import sha256
import sympy as sp

# Fixed synthetic corpus. Document tuple: id, kind, text.
imports='from support import assemble, validate as check, finalize as done, mesh\n'
body='''def solve(x, callback):
    """solve cache debug legacy callback; no claim of calls."""
    y = assemble(x)
    check(y)
    callback(y)
    return done(y)
'''
module=imports+body
support='''def assemble(x): return x
def validate(x): return x
def finalize(x): return x
def mesh(x): return x
def cache(x): return x
def debug(x): return x
def legacy(x): return x
'''
software=[('C01','code',body),('C02','imports',imports),
 ('C03','note','solve cache debug legacy'),('C04','note','solve cache debug validate'),
 ('C05','note','solve cache debug mesh'),('C06','note','solve cache legacy'),
 ('C07','note','assemble mesh'),('C08','note','assemble validate finalize'),
 ('C09','note','assemble mesh'),('C10','note','validate finalize'),
 ('C11','note','mesh'),('C12','note','finalize')]
science=[('P01','equation','ideal spring restoring F = -k*x; energy U = k*x**2/2; reference U(0)=0; k>0 and x real'),('P02','note','spring positive_force energy_double frequency'),
 ('P03','note','spring positive_force energy_double damping'),('P04','note','spring positive_force frequency zero_force'),
 ('P05','note','spring positive_force energy_double'),('P06','note','spring energy restoring damping'),
 ('P07','note','tangent restoring'),('P08','note','tangent energy restoring'),
 ('P09','note','energy frequency'),('P10','note','tangent damping'),
 ('P11','note','restoring energy'),('P12','note','tangent energy')]
code_targets=['assemble','validate','finalize','cache','debug','legacy','mesh','callback']
sci_targets=['restoring','energy','tangent','positive_force','energy_double','frequency','damping','zero_force']

def tokens(s): return set(re.findall(r'[a-z_][a-z_0-9]*',s.lower()))
def discover(docs, query, candidates):
    ids={d[0] for d in docs}; assert len(ids)==len(docs)
    # Index and independent row scan agree on query/candidate memberships.
    idx={t:{d[0] for d in docs if t in tokens(d[2])} for t in [query]+candidates}
    F=idx[query]; n,N=len(F),len(ids); rows=[]
    for t in candidates:
        K=len(idx[t]); W=F & idx[t]; y=len(W)
        direct=[d[0] for d in docs if query in tokens(d[2]) and t in tokens(d[2])]
        assert W==set(direct)
        p=K/N
        z=(y-n*p)/math.sqrt(n*p*(1-p)) if n and 0<p<1 else None
        rows.append(dict(target=t,n=n,N=N,K=K,y=y,witnesses=sorted(W),z=z,edge=y>0))
    return rows

def static_oracle(source):
    # Only the fixture grammar: imports from support, one undecorated function,
    # direct bare-name calls; parameter calls unresolved. No arbitrary Python analysis.
    tree=ast.parse(source); binding={}; fn=None
    support_defs={n.name for n in ast.parse(support).body if isinstance(n,ast.FunctionDef)}
    for stmt in tree.body:
        if isinstance(stmt,ast.ImportFrom) and stmt.module=='support' and stmt.level==0:
            for a in stmt.names:
                assert a.name!='*' and (a.asname or a.name) not in binding
                assert a.name in support_defs
                binding[a.asname or a.name]=a.name
        elif isinstance(stmt,ast.FunctionDef) and stmt.name=='solve' and fn is None:
            fn=stmt
        else: raise ValueError('out-of-profile module')
    assert fn and not fn.decorator_list and not fn.args.defaults and not fn.args.kwonlyargs
    assert not fn.args.posonlyargs and not fn.args.vararg and not fn.args.kwarg
    params={a.arg for a in fn.args.args}; hits={}; unknown={}
    # Python determines local binding over the function block, not by textual order.
    locals_={s.targets[0].id for s in fn.body if isinstance(s,ast.Assign) and len(s.targets)==1 and isinstance(s.targets[0],ast.Name)}
    # Restrict to straight-line simple assignment, docstring/call expr, return.
    for s in fn.body:
        if isinstance(s,ast.Assign):
            assert len(s.targets)==1 and isinstance(s.targets[0],ast.Name)
            expr=s.value; new=s.targets[0].id
        elif isinstance(s,(ast.Expr,ast.Return)): expr=s.value; new=None
        else: raise ValueError('out-of-profile statement')
        if isinstance(expr,ast.Constant) and isinstance(expr.value,str): pass
        elif isinstance(expr,ast.Name): pass
        elif isinstance(expr,ast.Call) and isinstance(expr.func,ast.Name):
            assert not expr.keywords and all(isinstance(a,ast.Name) for a in expr.args)
            name=expr.func.id
            evidence=(expr.lineno,expr.col_offset,ast.get_source_segment(source,expr))
            if name in params or name in locals_ or name not in binding:
                unknown.setdefault(name,[]).append(evidence)
            else: hits.setdefault(binding[name],[]).append(evidence)
        else: raise ValueError('out-of-profile expression')
    return hits,unknown

def code_labels(src):
    hits,unknown=static_oracle(src)
    return {t:('VERIFIED' if t in hits else 'UNRESOLVED' if t in unknown else 'NO_STATIC_WITNESS') for t in code_targets}

k,x,m,omega,c,v,F,U,Ftotal=sp.symbols('k x m omega c v F U Ftotal',real=True)
# Dimensions are M,L,T exponent vectors; numeric coefficients dimensionless.
dims={k:(1,0,-2),x:(0,1,0),m:(1,0,0),omega:(0,0,-1),c:(1,0,-1),v:(0,1,-1),F:(1,1,-2),U:(1,2,-2),Ftotal:(1,1,-2)}
def dim(e):
    if e.is_Number: return (0,0,0) if e!=0 else None # literal zero polymorphic in equality/addition
    if e.is_Symbol: return dims[e]
    if e.is_Mul:
        ds=[dim(a) for a in e.args]; assert all(d is not None for d in ds)
        return tuple(sum(d[i] for d in ds) for i in range(3))
    if e.is_Pow:
        base,power=e.args; assert power.is_Integer
        d=dim(base); return tuple(int(power)*z for z in d)
    if e.is_Add:
        ds={dim(a) for a in e.args}-{None}; assert len(ds)==1,ds
        return ds.pop()
    raise ValueError(e)

def equal_dims(a,b):
    da,db=dim(a),dim(b); return da is None or db is None or da==db
# Model: restoring force F=-kx, U=(1/2)kx², k>0, x real, zero energy at x=0.
# m>0, omega,c,v,Ftotal may vary independently; no oscillator dynamics or total-force premise.
subst={F:-k*x,U:k*x**2/2}
claims={'restoring':(F,-k*x),'energy':(U,k*x**2/2),
 'tangent':(-sp.diff(subst[F],x),k),'positive_force':(F,k*x),
 'energy_double':(U,k*x**2),'frequency':(omega**2,k/m),
 'damping':(Ftotal,-k*x-c*v),'zero_force':(F,sp.Integer(0))}
# Explicit independent countermodels, satisfying models for underdetermination.
base={k:2,x:3,m:2,omega:1,c:1,v:1,Ftotal:-7}
witnesses={'positive_force':(base,None),'energy_double':(base,None),'zero_force':(base,None),
 'frequency':(base|{omega:2},base),'damping':(base|{Ftotal:0},base)}
def science_oracle(mapping):
    out={}
    for name,(lhs,rhs) in mapping.items():
        assert equal_dims(lhs,rhs),name
        residual=sp.cancel((lhs-rhs).subs(subst,simultaneous=True)); num,den=sp.fraction(residual)
        # Here the only variable denominator is m, assumed >0.
        assert den==1 or den==m or (den.is_Rational and den!=0),den
        poly=sp.Poly(num,k,x,m,omega,c,v,Ftotal)
        if poly.is_zero: label='VERIFIED'; evidence='zero polynomial'
        else:
            bad,good=witnesses[name]
            assert bad[k]>0 and bad[m]>0 and residual.subs(bad)!=0
            if good is None: label='REFUTED_UNIVERSAL'; evidence=str(residual.subs(bad))
            else:
                assert good[k]>0 and good[m]>0 and residual.subs(good)==0
                label='UNRESOLVED'; evidence='both satisfying and violating models'
        out[name]={'label':label,'residual':str(residual),'evidence':evidence}
    return out

def metrics(rows,labels):
    # Materialized edges only; rank raw z; stable name tie-break for this research display only.
    ordered=sorted([r for r in rows if r['edge'] and r['z'] is not None],key=lambda r:(-r['z'],r['target']))
    positives={t for t,l in labels.items() if l=='VERIFIED'}
    def summary(rs):
        proposed={r['target'] for r in rs}; return {'proposed':len(rs),'verified':len(proposed&positives),'nonverified':len(proposed-positives),'unresolved':sum(labels[t]=='UNRESOLVED' for t in proposed),'verified_not_retrieved':sorted(positives-proposed)}
    return {'order':[r['target'] for r in ordered],'all_edges':summary(ordered),'top3':summary(ordered[:3]),'positive_z':summary([r for r in ordered if r['z']>0])}

cl=code_labels(module); sl0=science_oracle(claims); sl={t:r['label'] for t,r in sl0.items()}
assert cl=={'assemble':'VERIFIED','validate':'VERIFIED','finalize':'VERIFIED','cache':'NO_STATIC_WITNESS','debug':'NO_STATIC_WITNESS','legacy':'NO_STATIC_WITNESS','mesh':'NO_STATIC_WITNESS','callback':'UNRESOLVED'}
assert sl=={'restoring':'VERIFIED','energy':'VERIFIED','tangent':'VERIFIED','positive_force':'REFUTED_UNIVERSAL','energy_double':'REFUTED_UNIVERSAL','frequency':'UNRESOLVED','damping':'UNRESOLVED','zero_force':'REFUTED_UNIVERSAL'}
cr=discover(software,'solve',code_targets); sr=discover(science,'spring',sci_targets)
# Metamorphic discriminators: explicit controls, not extra labelled queries.
controls={}
whole=[('C01','code',module)]+software[2:]; wr=discover(whole,'solve',code_targets)
assert next(r for r in cr if r['target']=='finalize')['y']==0 and next(r for r in wr if r['target']=='finalize')['y']==1
assert code_labels(module)==cl; controls['granularity_alias_recovery']=True
# Replicate a decoy source as distinct indexed occurrences; not independent evidence.
dup=software+[('C13','note',software[2][2]),('C14','note',software[2][2])]; dr=discover(dup,'solve',code_targets)
assert next(r for r in dr if r['target']=='cache')['z']!=next(r for r in cr if r['target']=='cache')['z'] and code_labels(module)==cl
controls['duplicate_changes_score_not_static_relation']=True
changed=module.replace('return done(y)','return y'); assert code_labels(changed)['finalize']=='NO_STATIC_WITNESS'
controls['real_source_change_changes_relation']=True
# Equal analyzed incidence, different import-binding relation.
swapped_imports=imports.replace('finalize as done, mesh','mesh as done, finalize')
assert tokens(swapped_imports)==tokens(imports)
swap_docs=[(i,t,swapped_imports if i=='C02' else txt) for i,t,txt in software]
assert discover(swap_docs,'solve',code_targets)==cr
swap_labels=code_labels(swapped_imports+body)
assert swap_labels['finalize']=='NO_STATIC_WITNESS' and swap_labels['mesh']=='VERIFIED'
controls['same_incidence_different_binding']=True
# Binding conflict: shadowed alias is not an admitted target; no runtime assertion.
shadow=module.replace('    return done(y)','    done = callback\n    return done(y)'); h,u=static_oracle(shadow); assert 'finalize' not in h and 'done' in u
controls['shadowed_alias_not_resolved']=True
# Binding is local even for an assignment following a call; do not assert execution.
late=module.replace('    return done(y)','    done(y)\n    done = callback\n    return y'); h,u=static_oracle(late); assert 'finalize' not in h and 'done' in u
controls['whole_block_binding_not_sequential']=True
assert not equal_dims(U,k*x); controls['dimensional_error_detected']=True
assert equal_dims(U,k*x**2) and sl['energy_double']=='REFUTED_UNIVERSAL'; controls['dimension_match_not_sufficiency']=True
# If zero-reference assumption withdrawn, energy differs by independent constant.
C=sp.Symbol('C',real=True); assert sp.expand((k*x**2/2+C)-k*x**2/2)==C
assert C.subs(C,0)==0 and C.subs(C,1)!=0; controls['energy_reference_changes_entailment']=True
# Exact ideal-spring sign check, with distinct applied quasistatic balancing force role.
assert sp.expand(-sp.diff(subst[U],x)-subst[F])==0; controls['force_energy_derivative']=True
# Same analyzed token set for opposite signs; alternative stipulation is not the ideal model.
original=science[0][2]; signflip=original.replace('F = -k*x','F = +k*x')
assert original!=signflip and tokens(original)==tokens(signflip)
sign_docs=[(i,t,signflip if i=='P01' else txt) for i,t,txt in science]
assert discover(sign_docs,'spring',sci_targets)==sr
assert sp.expand((F+k*x).subs({F:k*x}))==2*k*x
assert (2*k*x).subs(base)!=0
controls['same_incidence_opposite_formula_sign']=True
# Currentness and authority gates. No actual mutation or production admission.
def identity(src, scope='synthetic-code-v1'):
    return (scope,sha256((src+'\n---support.py---\n'+support).encode()).hexdigest(),'static-binding-v1')
def gate(receipt,current,authority,domain_check_complete):
    if receipt['identity']!=current or not authority or not domain_check_complete: return 'HOLD'
    return 'ELIGIBLE_FOR_REVIEW' if receipt['label']=='VERIFIED' else 'HOLD'
rec={'identity':identity(module),'label':cl['assemble']}
assert gate(rec,rec['identity'],True,True)=='ELIGIBLE_FOR_REVIEW'
assert gate(rec,identity(changed),True,True)=='HOLD'
assert gate(rec,identity(module,'other-scope'),True,True)=='HOLD'
assert gate(rec,rec['identity'],False,True)=='HOLD' and gate(rec,rec['identity'],True,False)=='HOLD'
assert gate({'identity':rec['identity'],'label':'UNRESOLVED'},rec['identity'],True,True)=='HOLD'
controls['receipt_scope_authority_coverage']=True
# Exact candidate no-edge status does not imply false.
assert next(r for r in sr if r['target']=='tangent')['y']==0 and sl['tangent']=='VERIFIED'
controls['missed_true_science_relation']=True
print(json.dumps({'runtime':sys.version.split()[0],'sympy':sp.__version__,'software':{'rows':cr,'labels':cl,'metrics':metrics(cr,cl),'ast_witnesses':static_oracle(module),'whole_module_metrics':metrics(wr,cl),'duplicate_metrics':metrics(dr,cl)},'science':{'rows':sr,'oracle':sl0,'metrics':metrics(sr,sl)},'controls':controls},indent=2))

```

### Recorded stdout (complete)

```json
{
  "runtime": "3.13.5",
  "sympy": "1.14.0",
  "software": {
    "rows": [
      {
        "target": "assemble",
        "n": 5,
        "N": 12,
        "K": 5,
        "y": 1,
        "witnesses": [
          "C01"
        ],
        "z": -0.982707629823991,
        "edge": true
      },
      {
        "target": "validate",
        "n": 5,
        "N": 12,
        "K": 4,
        "y": 1,
        "witnesses": [
          "C04"
        ],
        "z": -0.6324555320336757,
        "edge": true
      },
      {
        "target": "finalize",
        "n": 5,
        "N": 12,
        "K": 4,
        "y": 0,
        "witnesses": [],
        "z": -1.5811388300841895,
        "edge": false
      },
      {
        "target": "cache",
        "n": 5,
        "N": 12,
        "K": 5,
        "y": 5,
        "witnesses": [
          "C01",
          "C03",
          "C04",
          "C05",
          "C06"
        ],
        "z": 2.6457513110645907,
        "edge": true
      },
      {
        "target": "debug",
        "n": 5,
        "N": 12,
        "K": 4,
        "y": 4,
        "witnesses": [
          "C01",
          "C03",
          "C04",
          "C05"
        ],
        "z": 2.2135943621178655,
        "edge": true
      },
      {
        "target": "legacy",
        "n": 5,
        "N": 12,
        "K": 3,
        "y": 3,
        "witnesses": [
          "C01",
          "C03",
          "C06"
        ],
        "z": 1.8073922282301278,
        "edge": true
      },
      {
        "target": "mesh",
        "n": 5,
        "N": 12,
        "K": 5,
        "y": 1,
        "witnesses": [
          "C05"
        ],
        "z": -0.982707629823991,
        "edge": true
      },
      {
        "target": "callback",
        "n": 5,
        "N": 12,
        "K": 1,
        "y": 1,
        "witnesses": [
          "C01"
        ],
        "z": 0.943879807448539,
        "edge": true
      }
    ],
    "labels": {
      "assemble": "VERIFIED",
      "validate": "VERIFIED",
      "finalize": "VERIFIED",
      "cache": "NO_STATIC_WITNESS",
      "debug": "NO_STATIC_WITNESS",
      "legacy": "NO_STATIC_WITNESS",
      "mesh": "NO_STATIC_WITNESS",
      "callback": "UNRESOLVED"
    },
    "metrics": {
      "order": [
        "cache",
        "debug",
        "legacy",
        "callback",
        "validate",
        "assemble",
        "mesh"
      ],
      "all_edges": {
        "proposed": 7,
        "verified": 2,
        "nonverified": 5,
        "unresolved": 1,
        "verified_not_retrieved": [
          "finalize"
        ]
      },
      "top3": {
        "proposed": 3,
        "verified": 0,
        "nonverified": 3,
        "unresolved": 0,
        "verified_not_retrieved": [
          "assemble",
          "finalize",
          "validate"
        ]
      },
      "positive_z": {
        "proposed": 4,
        "verified": 0,
        "nonverified": 4,
        "unresolved": 1,
        "verified_not_retrieved": [
          "assemble",
          "finalize",
          "validate"
        ]
      }
    },
    "ast_witnesses": [
      {
        "assemble": [
          [
            4,
            8,
            "assemble(x)"
          ]
        ],
        "validate": [
          [
            5,
            4,
            "check(y)"
          ]
        ],
        "finalize": [
          [
            7,
            11,
            "done(y)"
          ]
        ]
      },
      {
        "callback": [
          [
            6,
            4,
            "callback(y)"
          ]
        ]
      }
    ],
    "whole_module_metrics": {
      "order": [
        "cache",
        "debug",
        "legacy",
        "callback",
        "validate",
        "mesh",
        "assemble",
        "finalize"
      ],
      "all_edges": {
        "proposed": 8,
        "verified": 3,
        "nonverified": 5,
        "unresolved": 1,
        "verified_not_retrieved": []
      },
      "top3": {
        "proposed": 3,
        "verified": 0,
        "nonverified": 3,
        "unresolved": 0,
        "verified_not_retrieved": [
          "assemble",
          "finalize",
          "validate"
        ]
      },
      "positive_z": {
        "proposed": 5,
        "verified": 1,
        "nonverified": 4,
        "unresolved": 1,
        "verified_not_retrieved": [
          "assemble",
          "finalize"
        ]
      }
    },
    "duplicate_metrics": {
      "order": [
        "cache",
        "debug",
        "legacy",
        "callback",
        "validate",
        "assemble",
        "mesh"
      ],
      "all_edges": {
        "proposed": 7,
        "verified": 2,
        "nonverified": 5,
        "unresolved": 1,
        "verified_not_retrieved": [
          "finalize"
        ]
      },
      "top3": {
        "proposed": 3,
        "verified": 0,
        "nonverified": 3,
        "unresolved": 0,
        "verified_not_retrieved": [
          "assemble",
          "finalize",
          "validate"
        ]
      },
      "positive_z": {
        "proposed": 4,
        "verified": 0,
        "nonverified": 4,
        "unresolved": 1,
        "verified_not_retrieved": [
          "assemble",
          "finalize",
          "validate"
        ]
      }
    }
  },
  "science": {
    "rows": [
      {
        "target": "restoring",
        "n": 6,
        "N": 12,
        "K": 5,
        "y": 2,
        "witnesses": [
          "P01",
          "P06"
        ],
        "z": -0.4140393356054126,
        "edge": true
      },
      {
        "target": "energy",
        "n": 6,
        "N": 12,
        "K": 6,
        "y": 2,
        "witnesses": [
          "P01",
          "P06"
        ],
        "z": -0.8164965809277261,
        "edge": true
      },
      {
        "target": "tangent",
        "n": 6,
        "N": 12,
        "K": 4,
        "y": 0,
        "witnesses": [],
        "z": -1.732050807568877,
        "edge": false
      },
      {
        "target": "positive_force",
        "n": 6,
        "N": 12,
        "K": 4,
        "y": 4,
        "witnesses": [
          "P02",
          "P03",
          "P04",
          "P05"
        ],
        "z": 1.732050807568877,
        "edge": true
      },
      {
        "target": "energy_double",
        "n": 6,
        "N": 12,
        "K": 3,
        "y": 3,
        "witnesses": [
          "P02",
          "P03",
          "P05"
        ],
        "z": 1.4142135623730951,
        "edge": true
      },
      {
        "target": "frequency",
        "n": 6,
        "N": 12,
        "K": 3,
        "y": 2,
        "witnesses": [
          "P02",
          "P04"
        ],
        "z": 0.47140452079103173,
        "edge": true
      },
      {
        "target": "damping",
        "n": 6,
        "N": 12,
        "K": 3,
        "y": 2,
        "witnesses": [
          "P03",
          "P06"
        ],
        "z": 0.47140452079103173,
        "edge": true
      },
      {
        "target": "zero_force",
        "n": 6,
        "N": 12,
        "K": 1,
        "y": 1,
        "witnesses": [
          "P04"
        ],
        "z": 0.7385489458759964,
        "edge": true
      }
    ],
    "oracle": {
      "restoring": {
        "label": "VERIFIED",
        "residual": "0",
        "evidence": "zero polynomial"
      },
      "energy": {
        "label": "VERIFIED",
        "residual": "0",
        "evidence": "zero polynomial"
      },
      "tangent": {
        "label": "VERIFIED",
        "residual": "0",
        "evidence": "zero polynomial"
      },
      "positive_force": {
        "label": "REFUTED_UNIVERSAL",
        "residual": "-2*k*x",
        "evidence": "-12"
      },
      "energy_double": {
        "label": "REFUTED_UNIVERSAL",
        "residual": "-k*x**2/2",
        "evidence": "-9"
      },
      "frequency": {
        "label": "UNRESOLVED",
        "residual": "(-k + m*omega**2)/m",
        "evidence": "both satisfying and violating models"
      },
      "damping": {
        "label": "UNRESOLVED",
        "residual": "Ftotal + c*v + k*x",
        "evidence": "both satisfying and violating models"
      },
      "zero_force": {
        "label": "REFUTED_UNIVERSAL",
        "residual": "-k*x",
        "evidence": "-6"
      }
    },
    "metrics": {
      "order": [
        "positive_force",
        "energy_double",
        "zero_force",
        "damping",
        "frequency",
        "restoring",
        "energy"
      ],
      "all_edges": {
        "proposed": 7,
        "verified": 2,
        "nonverified": 5,
        "unresolved": 2,
        "verified_not_retrieved": [
          "tangent"
        ]
      },
      "top3": {
        "proposed": 3,
        "verified": 0,
        "nonverified": 3,
        "unresolved": 0,
        "verified_not_retrieved": [
          "energy",
          "restoring",
          "tangent"
        ]
      },
      "positive_z": {
        "proposed": 5,
        "verified": 0,
        "nonverified": 5,
        "unresolved": 2,
        "verified_not_retrieved": [
          "energy",
          "restoring",
          "tangent"
        ]
      }
    }
  },
  "controls": {
    "granularity_alias_recovery": true,
    "duplicate_changes_score_not_static_relation": true,
    "real_source_change_changes_relation": true,
    "same_incidence_different_binding": true,
    "shadowed_alias_not_resolved": true,
    "whole_block_binding_not_sequential": true,
    "dimensional_error_detected": true,
    "dimension_match_not_sufficiency": true,
    "energy_reference_changes_entailment": true,
    "force_energy_derivative": true,
    "same_incidence_opposite_formula_sign": true,
    "receipt_scope_authority_coverage": true,
    "missed_true_science_relation": true
  }
}
```

## 10. Disposition and termination

Pass 3 completes the planned synthetic domain-specific examination. Three passes now cover conceptual/mathematical foundations, formula/implementation correspondence limits, and bounded software/scientific correspondence. The appropriate next step is **repository reconciliation and targeted qualification**, not an unrestricted fourth reading of the same article. Historical source inspection D01 remains blocked and should be activated only when a pinned historical implementation is available or an owner-approved alternative profile is chosen. Further actual software/scientific validation is warranted only when a concrete S06/S11 consumer and independently specified evidence/acceptance scope are selected. No automatic activation, new mandatory corpus, production implementation, or S06 closure. The principal conclusion is that implicit corpus incidence is useful as a proposal-generation view, but semantic relation identity, source correspondence, reasoning, and admission require separately adequate representations and checks.

**Recommended questions**

1. When the GitHub connection returns, can you reconcile all three SKG reports with the approved S06/S11 records and current MF register without duplicating existing foundations?
2. Which specific source occurrence, binding and mathematical-model records must be retained so the S06 candidate representation preserves each selected S11 query?
3. How should a real bounded S06/S11 evaluation compare lexical and structural/symbolic candidate generators using independent labels, unresolved outcomes and coverage controls?
