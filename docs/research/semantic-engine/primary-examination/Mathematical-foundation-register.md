# Mathematical foundation register — PE-01 through PE-32

**Revision 28 | 2026-12-09 | Bounded restructuring, active candidate layer, routing and backlog.**

Historical extraction baseline: Revision 27 (PE-01..32). Read Revision 28 protocol below before applying historical lifecycle instructions.

Inventory: 452 grouped entries (PE-01: 12; PE-02: 11; PE-03: 9; PE-04: 6; PE-05: 10; PE-06: 10; PE-07: 21; PE-08: 24; PE-09: 23; PE-10: 24; PE-11: 28; PE-12: 18; PE-13: 16; PE-14: 10; PE-15: 12; PE-16: 9; PE-17: 12; PE-18: 11; PE-19: 10; PE-20: 14; PE-21: 9; PE-22: 10; PE-23: 12; PE-24: 14; PE-25: 13; PE-26: 10; PE-27: 17; PE-28: 12; PE-29: 16; PE-30: 16; PE-31: 15; PE-32: 18), all qualification pending.

**Status: UNQUALIFIED RESEARCH REGISTER.** The purpose is to retain the mathematics developed in the primary-source examinations for later independent proof, literature verification, correction or rejection. It is not a set of accepted axioms, a completed mathematical literature review, an implementation specification or an assertion of original mathematical discovery. PE-32 completed within supplied chapter examination scope; Batch A complete, Batch B complete (20/20). S01–S12 literature review remains ON HOLD. After both source batches and the literature review, conduct a separate mathematical qualification campaign before relying on these results in development. No changes to existing OI dispositions, code, tests, dependencies or branches other than the requested main-branch research documentation.

## 0. Scope, evidence and lifecycle

Extracted from the six complete committed PE records, reopened at repository revision 8dc28a62292ece8c37bd6e5d763429da561ad037, not from recollection alone. Source papers were examined in their respective PE turns; not re-read wholesale in this consolidation. The original PE files preserve page locators, full contextual arguments, source versions, prior computations and limitations. The register captures each substantive mathematical definition, result, counterexample, finite test and formalizable proposal from those records, grouping overlapping statements by shared obligations. It is exhaustive in intent for those six records, not a claim that every possible mathematical consequence has been enumerated. New formal precision and corrections here are explicitly identified; no attribution of our constructions to source authors.

| Kind/status | Meaning |
|---|---|
| D | Candidate definition or formalization; check well-definedness and adequacy, not truth of a stipulation |
| P | Proposition with a provisional analytic argument, including elementary or standard results; independent proof/review pending |
| S | Standard or source-reported result whose exact statement, assumptions and published proof must be checked |
| X | Counterexample to a specified unrestricted claim; retain witness and check admissibility |
| F | Finite calculation or exhaustive check in a declared toy universe, executed in earlier PE turns; replay pending |
| C | Conjecture, conditional design hypothesis or formalization problem; may require narrowing or rejection |

Tags may coexist. Every numbered entry has qualification status PENDING, including P and F. Do not equate PENDING with mathematical falsity or an open problem in the literature. Neither citation metadata nor a passing toy experiment is a general proof. A conjecture is not a theorem; an engineering proposal may not yet be a well-posed mathematical proposition. A source attribution requires exact primary-source support; standard results are included even when already known. Source-reported philosophical statements may require conceptual rather than theorem verification.

Each item records a stable MF identifier, provenance (PE section / source locator), mathematical statement, available argument/evidence, limitation and future verification task. Keep IDs stable; corrections append a new revision with old statement, reason and dependency impact. Never silently replace a false statement. Future records must add: exact formal statement/profile, assumptions and definitions, dependencies, proof reference or self-contained derivation, countermodels or finite check details where appropriate, independent review/checker result, reviewer/date, disposition and admitted scope. Acceptable terminal dispositions: VERIFIED_WITHIN_SCOPE, REVISED_AND_VERIFIED, REFUTED_WITH_WITNESS, DEFERRED_WITH_REASON, BLOCKED_WITH_OWNER, or DEFINITION_ACCEPTED_WITH_SCOPE (only for definitions). An externally proven theorem still needs correct statement and applicability checks. A conjecture that remains unresolved cannot be a required premise of accepted downstream development.

### Notation and shared provisional assumptions

L a declared language, Φ its well-formed formulas (sentences unless assignments explicitly carried); K a class of admissible models or model/assignment pairs; M* intended model; Γ, Δ, T premise sets or background theories; R proof calculus. Standard classical bivalent satisfaction is used in the elementary results unless otherwise stated. For factual or independence conclusions require satisfiable premise set within K, not just K nonempty. K may be finite in toy checks but open-world reasoning does not mean all domains are finite or closed. A semantic profile specifies logical and nonlogical vocabulary, fixed/varying symbols, interpretation, domains, admissible models, rules, binding, and scope/version. Terms "true", "known", "believed", "supported", "verified" and "admitted" are not interchangeable. Distinguish logical relation, actual proof artifact, verification activity and authorized conclusion. No general paraconsistent or modal logic is selected.

For readability use ordinary Unicode mathematical notation and prose. Greek letters in source formula schemata are metavariables unless explicitly object-language symbols. In formulas involving open expressions, satisfaction includes a common admissible assignment. Unsubscripted entailment is classical and profile-relative; do not silently reuse result across different K or logics.

## 1. PE-01 — implication, context, substitutions and information

Source: [PE-01](PE-01-U01-meanings-of-implication.md), U01 Corcoran (1973), §§1–9, printed pp.59–76.

### MF-01-01 — Material conditional, semantic consequence, derivability [D]
v(A→B)=¬v(A)∨v(B); Γ⊨_K B iff every M∈K satisfying Γ satisfies B; Γ⊢_R B iff a finite correct proof exists under R from Γ. Distinguish object-language connective, semantic metarelation, proof-existence metarelation and actual checked proof event. Provenance PE-01 §2. Task: formalize syntax/satisfaction/proof judgment separately, verify language and assignment assumptions. A failed proof search, false premise in one model, and invalid submitted proof are not countermodels in general.

### MF-01-02 — Information order via model sets [D,P]
Mod_K(Γ)={M∈K:M⊨Γ}. Γ⊨_K B iff Mod_K(Γ)⊆Mod_K({B}); for sets Δ, Γ⊨Δ iff Mod_K(Γ)⊆Mod_K(Δ). Define Cn_K(Γ)={B:Γ⊨_K B}. Stronger information corresponds to a smaller model family in this extensional account. Γ⊨Δ and Δ⊨Γ iff model sets equal iff consequence sets equal (given same language and reflexive satisfaction). Proof sketch by subset definition; equivalence via reflexivity and cut. PE-01 §2 and chat model-set reconstruction; PE-06 §7. Task: verify order/preorder/quotient and monotonicity of Cn, without claiming complete account of intensional meaning. No numerical information measure selected.

### MF-01-03 — Soundness, completeness and incompleteness qualifications [S]
For sound R, Γ⊢_R B⇒Γ⊨_K B; completeness of R relative to K gives converse. Standard classical first-order completeness for all structures of a theory differs from effective axiomatizability of truths of intended arithmetic model. Even with soundness/completeness, search need not decide arbitrary entailment; invalid proof attempt doesn't refute theorem. PE-01 §2. Corcoran's proper-inclusion claim in §4 is not adopted universally. Task: retrieve exact soundness/completeness, compactness if needed, incompleteness and undecidability statements with their assumptions and proofs; distinguish sentence truth in N from theoremhood in effective theories. No historical Goldbach/Fermat claims promoted to results.

### MF-01-04 — Conditional disjunction versus independence [P,X,F]
For distinct independent propositional atoms p,q with all four valuations, (p→q)∨(p→¬q) is tautological; p⊭q (p=1,q=0), p⊭¬q (p=1,q=1). Both witnesses meet p. PE-01 §§3,10. Prior executed enumeration: four valuations; disjunction true four times. Task: truth-table proof and exact relation to MF-06-06; don't generalize independence to arbitrary p,q or other logics.

### MF-01-05 — Premise smuggling and exact hypothesis contract [P,X]
{A,A→B}⊨B; A alone does not generally entail B. For independent p,q, model p=1,q=0 disproves p⊨q. For sound proof with actual premise set Π, advertised Γ is sufficient if Γ⊨Π (in same profile); syntactic Π⊆Γ is a sufficient special case, not necessary. Extra premise may be independently derivable or discharged by valid rules; must audit undischarged assumptions, not every local hypothesis. PE-01 §§3–4,9–10; PE-04 §4. Task: prove under scoped proof calculus and specify local/undischarged premise accounting. Witness valid modus ponens proving different claim than advertised. Scientific control: square invertible K and Ku=f imply u=K⁻¹f; Ku=f alone need not imply invertibility.

### MF-01-06 — Twelve-sense implication matrix [D]
I1(A,B): intended-valuation truth of A→B; I2(A,B): A⊨_K B; I3(A,B): A⊢_R B. Let T(A) be actual truth in specified interpretation, C tacit background. For each i=1,2,3 record four readings:
I_i(A,B); I_i(A∧C,B); T(A)∧I_i(A,B); T(A)∧I_i(A∧C,B).
3×2×2=12 conceptual variants, not mutually exclusive and not exhaustive of §7. PE-01 §5, Corcoran §§1–6 summary. Task: check textual reconstruction and specify scopes for each relation and rule; compare compositional encoding vs independent types. Distinguish assertion of A true from actually established A true.

### MF-01-07 — Factual-context gap; reflexivity [P,X]
At one classical valuation T(A)∧I1(A,B) iff A∧B true; T(A)∧I1(A∧C,B) does not entail B (A=1,C=0,B=0). Likewise A∧C⊨B with A actually true does not license B unless C or other sufficient context established. For I2 use C=B, A=1,B=0 witness; I3 analogous in sound calculus. Nonfactual A implies A reflexive for classical material/semantic and reflexive proof relations; truth-presupposing variant can fail when A false. PE-01 §§4–5. Task: formalize admission requirements with support distinct from actual truth, verify conjunction cases and vacuous implication; no auto-admission from satisfiable or accepted premises.

### MF-01-08 — Missing premise problem and trivial solutions [D,P,C]
Seek C such that Γ∪{A,C}⊨B. Choosing C=B always satisfies entailment, as does C=A→B by modus ponens; inconsistent C also vacuously suffices. Logical sufficiency alone does not recover intended missing premise or explanation. PE-01 §4. Task: prove trivial witnesses; later specify admissible hypothesis grammar, consistency, relevance, nontriviality, evidential status and non-uniqueness. Conjecture/problem: bounded candidate-premise discovery with independent checking can preserve alternatives without promoting them as facts. Not a theorem of abduction or unique recovery; U11 information recovery reserved Batch B.

### MF-01-09 — Domain variation and generalized expressions [D,P,X]
Fixing subject s and object f in E(s,f)→L(s,f), quantifying subject only, object only, or both yields distinct formulas: ∀x(E(x,f)→L(x,f)), ∀y(E(s,y)→L(s,y)), ∀x∀y(E(x,y)→L(x,y)). The both-vary formula entails each restricted formula under standard denotation, converse not generally. ∃x∃y(x≠y) holds on every exactly-two-object domain with standard identity; singleton refutes unrestricted validity. PE-01 §6.1. Task: produce countermodels for restricted generalizations, distinguish fixed-domain substitutional truth vs varying-domain model consequence, inspect Russell/Tarski historical sources only later. No automatic universal claim over all source versions from snapshot closure.

### MF-01-10 — Relative implication and substitution-family monotonicity [D,P]
For fixed compatible interpretation and well-typed uniform substitutions F, define Rel_F(A,B) iff ∀σ∈F, Truth(σA)⇒Truth(σB). If F1⊆F2 then Rel_F2⇒Rel_F1 by restriction of universal quantifier. Rel_{id} equals material implication at fixed interpretation. If F empty, relation vacuous; symbol-set inclusion alone need not imply substitution-family inclusion under typing and constraints. PE-01 §6.2. Task: verify theorem and side conditions, uniform repeated bindings and admissible counterexample, source comparison with Bolzano; no independent endpoint replacements. Candidate generalization search is limited to declared families; samples cannot establish unrestricted property.

### MF-01-11 — Cut, context union and heterogeneous relation composition [P,C]
A⊨_K B, B⊨_K D⇒A⊨_K D. More generally Γ1∪{A}⊨B, Γ2∪{B}⊨D imply Γ1∪Γ2∪{A}⊨D, same K, bindings and language. Derive by satisfaction/cut; factual admission requires compatible, supported background. Material implication transitive under same valuation but not evidence of logical consequence. PE-01 §§6.3,9. Conjecture/design problem: typed relation composition system can license only justified mixed paths (evidence, cause, grounding, explanation, provenance, entailment). No blanket transitivity/symmetry/inverse. Task: prove pure cut and context composition, develop exact composition signature and soundness theorem later; construct adverse mixed-kind paths. Thermometer observation may ground judgment of temperature while physical cause direction reverse; not formal causal theorem.

### MF-01-12 — Semantic relation and carrier realization [C]
Proposed n-ary premise-set representation/reification preserving jointly sufficient premises, distinct consequence kinds, contexts, proof/countermodel and actual activity. A binary edge per premise must not imply independent sufficiency. PE-01 §§7,9; PE-02–04 extensions. Task: define graph encoding/decoding and prove preservation/reflection of typed argument identity, incidence and admitted inference under selected profile; counterexample to lossy edge flattening. Until formalized, not a general graph representation theorem.

## 2. PE-02 — semantic entities, interpretation, identity and pragmatic logic

Source: [PE-02](PE-02-U03-sentence-proposition-judgment-statement-fact.md), U03 Corcoran (2009), pp.71–103. Author's ontology is a recommended conceptual framework, not proved universal.

### MF-02-01 — Sorts, acts and commitments [D,C]
Candidate distinct sorts: expression type E, message M, coherent proposition P⊆M, referent O, world-state/fact representation, source instance, judgment/consideration event, assertion event, holder-specific commitment state and evidence. Proposed CommitmentUpdate(holder,p,prior,new,grounds,time) separate from assertion event. PE-02 §§1–4,7. Task: define typed signatures and relation domains/codomains, formalize time/context and provenance; demonstrate representation of multiple expressions and acts for one proposition. No theorem that graph data model captures human judgment or LLM internal beliefs; no adoption of metaphysical claims about eternal facts.

### MF-02-02 — Contextual interpretation and hybrid expression [D,C]
I⊆E×C×M, I(e,c)={m:(e,c,m)∈I}, h=(e,c,m,π,ρ), π profile, ρ provenance. Interpretation partial/multivalued; reference a distinct typed partial relation. If context does not capture occurrence-dependent meaning, include source-instance parameter. Empty candidate set does not establish incoherence or meaninglessness; singleton found is not proven unique without coverage. PE-02 §§4–5. Task: specify completeness/admission criteria for resolution, evidence of alternative interpretations, ambiguity vs incompleteness. Candidate schema not a formal algorithm for natural-language meaning.

### MF-02-03 — Identity and equivalence lanes [D,C,X]
Distinguish expression equality, binding identity, referent equality, logical equivalence in K, intensional proposition identity, token/occurrence and evidence identity. x=0 and 0=x equivalent under standard equality, yet no proof of identical intensional meaning; same string x=0 in different scopes may denote different variables. PE-02 §§5–6. Task: formalize identity criteria and equivalence relations, permissible substitution congruences, and counterexamples in opaque contexts; do not merge on string, embedding, hash, graph isomorphism or truth-value equivalence alone. Logical equivalence under same K is an equivalence relation; proof obligation included. No claim different surface expressions necessarily different proposition.

### MF-02-04 — Coherence, contradiction and unknown [D,C]
Candidate separate axes: syntax recognized, interpretation resolved, message category/coherence, truth evaluation, support signs, attitude and verification/authority. P∧¬P well-formed and classically unsatisfiable, while unknown well-formed P may be true or false. Ill-typed message under chosen profile is not automatically false or objectively meaningless. PE-02 §§3–4. Task: define partial interpretation and admissible evaluation, distinguish unresolved category, vagueness, ambiguity, conflict and explicit negation. No selected general paraconsistent or many-valued calculus.

### MF-02-05 — Type–occurrence–token counting and preservation [D,P,F,C]
For finite word type of length n, occurrence positions 1..n; character types distinct alphabet symbols present; m full represented copies give mn positions. In 'letter', 4 distinct character types, 6 positions, 2 t positions; 3 copies give 18 positions, 6 t. PE-02 §§6,10. Prior executed count. f(x,x) has two argument occurrences and shared expression type; shared binding requires scope evidence. Candidate representation (type, parent/path/role, snapshot/document/span/instance). Task: prove round-trip preservation of order, multiplicity, incidence and source identity for a specified encoding; distinguish parser tokens vs physical tokens; duplicate evidence not independent. Combinatorics elementary, graph-preservation conjecture unproved.

### MF-02-06 — Affine quantity categories [P,F]
Point conversion F(T)=9T/5+32; interval conversion ΔF=9ΔC/5 follows by subtraction F(T2)−F(T1). 10°C point=50°F; 10 Celsius-degree difference=18 Fahrenheit degrees; F(20)−F(10)=18. PE-02 §§2.3,10. Prior executed arithmetic. Task: verify affine-space point/displacement laws and typed scientific quantity operations, coordinate frames/origins, not just dimensional equality. Other scientific analogies (position/displacement, field/gradient) require separate formal type rules, not identical affine structure.

### MF-02-07 — Graph path and transitivity counterexample [P,X,F]
On three distinct vertices, loop-free simple directed graph has 6 possible ordered edges, 2^6=64 graphs; 2^4=16 contain a→b and b→c, 8 with a→c and 8 without. Prior executed enumeration PE-02 §§8.1,10. Therefore R(a,b),R(b,c) alone do not entail R(a,c) over arbitrary such relations. With separately admitted ∀x∀y∀z((R(x,y)∧R(y,z))→R(x,z)), shortcut follows. Task: verify count and model witness, qualify loops/multigraphs, distinguish positive-length reachability transitivity from direct adjacency. Related MF-01-11 and MF-04-04. Never infer transitivity of all semantic edges.

### MF-02-08 — Affirmation, denial and implicature [D]
For statement event s with coherent content P_s, define Aff(s)={q:P_s⊨q}, Den(s)={q:P_s⊨¬q}, J(s)=attributed implicatures; SD(s) iff J(s)∩Den(s)≠∅, SA(s) iff J(s)∩Aff(s)≠∅. PE-02 §8.2, source §9. These are our classical set reconstructions. Task: verify against source and refine contextual/deictic bindings and evidence for J. J is not automatically equal to Aff or independently true. Attribution not necessarily computable or decidable. Proposed closure of J under consequence is source convention, to examine not adopt universally.

### MF-02-09 — Self-denial, correctness and half-truth [P,X,C]
Define correctness: all affirmed and implicated propositions true in common evaluation; incorrect if any false. If SD(s), there is q∈J∩Den, hence P_s entails ¬q. Under sound bivalent semantics, if P_s true then q false; if P_s false, P_s itself affirmed by reflexivity. Thus SD⇒incorrect. If contradictory P_s and explosive classical consequence, Aff=Den=Φ; SD and SA both hold if J nonempty, neither follows for empty J. SA not sufficient for correctness (choose contradictory content and nonempty J, or contingent false content affirming true tautology implicated). Half-truth candidate: all affirmations true and some implicated proposition false; requires positive evidence for attribution and evaluations, not missing support. PE-02 §8.2. Task: formal proof under explicit common model, refute unrestricted generalization to arbitrary nonexplosive semantics, verify definitions in source. No claim about deception or intention.

### MF-02-10 — Moore-style pragmatic conflict [P,X,F]
Let b abbreviate B_a(p) as independent Boolean atom in toy abstraction. p∧¬b satisfiable at p=1,b=0; adding attributed implicature b makes conjunction unsatisfiable. Four valuations checked in PE-02 §§8.2,10. Content not contradictory by itself in abstraction; conclusion depends on pragmatic convention and actual logic of belief. ¬B_a(p) need not equal B_a(¬p); later prove under selected doxastic profiles (e.g. neither accepted). Task: separate pragmatic consistency from semantic consistency, formal belief countermodel after PE-07, no inference to internal model belief or human sincerity.

### MF-02-11 — Source correspondence and causal/pragmatic relation licenses [C]
Candidate separate typed mappings from source occurrence to expression/meaning, proposition to referent/world condition, and assertion or execution event to observed effect. Logical entailment not event causation; mention of function not call, call syntax not execution. PE-02 §§3,7–8. Task: formulate preservation/reflection properties for graph extraction and semantics, exact assumptions for composition (including stipulated J-closure), counterexample to treating quoted/hypothetical content as fact. Do not assert topology alone establishes causal or evidential semantics.

## 3. PE-03 — schemata, substitution and binding

Source: [PE-03](PE-03-U05-schema.md), U05 Corcoran and Hamid, SEP Schema, 2016 revision, §§1–4.

### MF-03-01 — Schema, admissible bindings and instances [D]
S=(T,C,L), where T template, C side conditions, L target language/profile. Bind(T,L) candidate bindings; Adm_S={σ∈Bind(T,L): instantiation defined and C(σ)}; Inst(S)={σ(T):σ∈Adm_S}. Instantiation may be typed partial operation with correlated positions, not raw string replacement. Side condition may not be decidable. PE-03 §1. Task: exact domains, substitution semantics, schema identity and version; empty Adm yields vacuous universal validity, not applicability. Separate template, instance type/token, argument denotation and actual inference.

### MF-03-02 — Schema identity versus instance equivalence [P,C]
Same T with different C can yield different or disjoint instance sets (one slot permits only p vs only q). Different T/C may yield same set (rename placeholder with bijection preserving constraints and output). If bijection f:Adm_S1→Adm_S2 and σ(T1)=f(σ)(T2), then instance sets equal by both inclusions. Converse not generally requires bijection (multiple bindings may instantiate same output). Same syntactic instance family not automatically same interpreted meaning across L. PE-03 §§1,3. Task: prove criterion and counterexamples, choose equivalence notions without conflation of intensional side conditions. Finite samples cannot decide arbitrary infinite family equality absent further assumptions.

### MF-03-03 — Uniform replacement, excluded middle, modus ponens [P,X,F]
Classical A∨¬A valid for every admissible repeated binding; A∨¬B can fail at A=0,B=1. MP schema A,A→B/B valid; p,r→q/q invalid at p=1,r=0,q=0. Prior eight-valuation enumeration PE-03 §§1,5. Task: formal proof, exact binding equality and role preservation, distinguish well-formed schema instance from independently valid inference. Correlated placeholders in naming/induction need defined transformations. No conclusion that premise is true merely from valid instance.

### MF-03-04 — Free substitution and capture avoidance [P,X,F,S]
φ(x)=∀y R(x,y); substitution x:=y naively produces ∀y R(y,y), capturing free y. Correct capture-avoiding replacement after fresh alpha-renaming yields ∀z R(y,z) or reject as not free-for per calculus. D={0,1}, R equality: correct formula false for each y, captured formula true. Prior finite check PE-03 §§2,5. Task: find/prove substitution lemma and alpha-equivalence preservation under selected grammar; prove implementation candidate only after exact binding semantics. No full substitution algorithm established here.

### MF-03-05 — Generalization side condition [S,P,X]
Under standard first-order semantics, validity of Φ→Ψ(x) permits validity of Φ→∀xΨ(x) if x not free in Φ, with compatible assignments and no additional x-dependent assumptions. Counterexample without condition: x=0→x=0 valid; x=0→∀x(x=0) false for assignment x=0 in domain {0,1}. PE-03 §2. Task: formal proof and exact deduction-rule conditions, distinguish theorem generalization from inference under open hypotheses. Do not infer correctness of unrestricted variable substitution.

### MF-03-06 — Induction schema and second-order distinction [D,S]
First-order induction instance for admissible formula P(x,parameters): [P(0)∧∀x(P(x)→P(s(x)))]→∀xP(x), with parameter closure as required, capture-safe substitutions. Infinitely many syntactic formula instances can be specified by one finite template/side-condition description. In full second-order formulation P genuinely quantified over predicates/subsets, not syntactic metavariable. Full second-order induction has stronger semantics than first-order scheme under appropriate shared arithmetic axioms; exact comparison and Henkin qualification pending. PE-03 §2, MF-04-03. Task: verify exact statement/strength (including categoricity only with appropriate full axioms), proof and scope, and finite description vs infinite instantiation. No general effective proof procedure for full second-order validity claimed. Original source formula punctuation issue retained in PE record.

### MF-03-07 — Schematic coverage and rule licensing [D,C]
Distinguish specified family Inst(S), generated instances, independently checked instances, observed source tokens, actual licensed applications. Finite enumeration subset cannot prove all instances valid without complete finite universe or uniform proof. Syntactic admissibility is not semantic soundness. PE-03 §§1–3. Task: prove scoped enumeration completeness/soundness for chosen finite fragment, formulate unknown/invalid/no-match distinction, verify rule using MF-04-01/02. Truth-schema naming and object-language use must remain distinct; Convention T is adequacy criterion (source claim to verify), not decision procedure for arbitrary truth. PE-05 refines this.

### MF-03-08 — BARBARA distinctness and syllogism [P,F]
M⊆P, S⊆M⇒S⊆P by inclusion transitivity. For three possible noun symbols, 3^3=27 uniform assignments to P,M,S; 3!=6 pairwise distinct assignments. Prior PE-03 §§4–5 computation. Repeated nouns may preserve logical soundness but violate stipulated original schema. Task: verify syllogistic reconstruction, counts and distinctness not logically necessary for inclusion argument; historical claims deferred. No inference from counts to semantic validity.

### MF-03-09 — Schema instantiation and graph representation preservation [C]
Template tokens are not schema instances; instance types may have multiple tokens. Candidate typed graph matcher/instantiator must preserve occurrence roles, uniform and correlated bindings, admissibility and source lineage. PE-03 §§1,3. Task: formalize instantiation mapping and prove soundness/reflection under explicit restrictions, plus coverage if finite; demonstrate counterexamples to raw string and edge matching. A compact representation can introduce validation obligations; no theorem of lower complexity or ontological economy.

## 4. PE-04 — truth and consequence preservation

Source: [PE-04](PE-04-U07-truth-and-consequence-preservation.md), U07 Corcoran (2014), one-page Bulletin abstract. Formal reconstruction ours.

### MF-04-01 — Deduction-system preservation definitions [D,P]
Let D contain allowed finite deduction records d=(Π_d,q_d), M*∈K. TP_M*(D) iff ∀d∈D, M*⊨Π_d⇒M*⊨q_d. CP_K(D) iff ∀d,Π_d⊨_K q_d. CP_context(D) iff ∀Γ,d, Γ⊨_K Π_d⇒Γ⊨_K q_d. CP_K iff CP_context: forward by cut, reverse Γ=Π_d using reflexivity. PE-04 §§1–2. Task: check source definitions and verify equivalence for declared consequence relation, finite premises and compatible assignments. Distinguish deduction-system property from single tested execution.

### MF-04-02 — Relative truth preservation versus consequence [P,X,F]
CP_K(D) iff ∀M∈K TP_M(D), hence CP_K⇒TP_M* if M*∈K. In singleton K equality holds. Converse for fixed M* fails: rule (p→p)/q preserves truth at valuation q=true, fails consequence over all four valuations; q=false gives two countermodels. Prior PE-04 §§2,7 computation. Task: proof quantifier order, scope membership and sample limitation. Standard truth preservation over all admissible models already equals CP, not contradiction of textbook soundness. No inference from finite sample of deductions to TP over infinite D.

### MF-04-03 — Induction countermodel and theory dependence [P,X,F,S]
In L={0,s,=}, P(x)=x=0∨∃y x=s(y). Base P(0) valid by reflexivity; step ∀x(P(x)→P(s(x))) valid by witness y=x for s(x)=s(y). Conclusion ∀xP(x) true in standard N but not pure FOL validity: D={0,1}, zero=0, s(0)=s(1)=0. Both premises true, P(1) false. On two elements four successor functions [0,0],[0,1],[1,0],[1,1] yield conclusion F,T,T,T, base/step T in each; prior executed check PE-04 §§3,7. This is not a PA model. With induction instance/theory PA, base+step entail conclusion. Task: verify explicit formulas and analytic validity independently of finite enumeration, verify relevant PA derivation and source interpretation of "tautological"; do not call induction unsound in PA. Connect MF-03-06.

### MF-04-04 — Compositional consequence preservation [P,C]
Finite proof sequence q1,...,qn with initial statements in or consequences of Γ and each step licensed Π_i⊨_K q_i, Π_i drawn from earlier verified statements, implies Γ⊨_K q_i for every i by induction and cut. If rule requires T_i, include union of used background theories, same profile and assignments; discharged assumptions require explicit calculus treatment. PE-04 §4. Task: formal proof for finite sequences/DAGs and exact hypothesis accounting; extension to graph proof encoding and cross-profile translation requires separate proof (conjecture). No automatic result for cyclic justification, invalid intermediate rule or incompatible semantic profiles.

### MF-04-05 — Conditional proof versus factual admission; vacuity [P,C]
Sound consequence with all premises true in actual admissible model ensures conclusion true in that model. If premises unknown, implication may hold without conclusion established. If Mod_K(Γ)=∅, every classical entailment Γ⊨_K q holds vacuously; not factual evidence. Enlarging Γ or narrowing K monotonically preserves existing consequence but may introduce vacuity. PE-04 §§4–6. Task: verify model inclusion and scope/consistency conditions, define admission and support contract separately, no automatic promotion from stored belief. Distinguish actual known truth vs merely asserted true; no adoption of unrestricted explosion for epistemic policy.

### MF-04-06 — Rule qualification and independent verification [D,C]
Candidate record R=(T,C,L,K,Γ,V): template, side conditions, language/interpretation, admissible models, theory, verification contract. PE-04 chat and §§6,8; shared MF-03-01. Task: state soundness contract for rule instances and proof checker; demonstrate actual proof step valid under exact theory, not merely correct final value. Independent oracle and corrupted receipt controls. Structural correctness, schema matching, consequence license and factual admission remain separate. Engineering hypothesis, not proof checker correctness result.

## 5. PE-05 — truth schema, propositional skeleton and normalization

Source: [PE-05](PE-05-U06-tarski-t-schema-tautology.md), U06 Zalta (2014), manuscript pp.1–8, DOI 10.1093/analys/ant099.

### MF-05-01 — Relational lambda formation and conversion [D,S]
For n≥0, [λ y1…yn φ] is n-place relation term; application to x1…xn yields formula. Conversion: [λ y1…yn φ]x1…xn ≡ φ[x1/y1,…,xn/yn] with permitted simultaneous capture-safe substitution. At n=0, [λφ] both zero-place term and formula, introduces no bound variables. Term denotes proposition; formula role truth attribution under source semantics. PE-05 §2, manuscript pp.1–3 n.1. Task: verify mutual recursive grammar, conversion rule and semantics, assignments for open φ, arity/type distinction. No identification with arbitrary functional programming lambda or unrestricted truth predicate.

### MF-05-02 — Sentential vs propositional truth schema [D,S]
Sentential Tr(⌜φ⌝)↔φ (name vs use), propositional [λφ]≡φ in source formalism. Convention T adequacy condition on truth definition not blanket proof of arbitrary content. PE-03 §2, PE-05 §§1–2,6. Task: retrieve/check exact Tarski language levels, definitions and assumptions; compare Zalta's formulation and Cook's sentential objection without assuming dispute settled. No diagonalization or self-reference result.

### MF-05-03 — Prime/non-prime valuation structure and recursion [D,P]
In Zalta's truth-functional decomposition, positive-arity relation applications, simple zero-place constants/variables and quantified formulas ∀αψ are primes (under chosen grammar); ¬,→ and complex zero-place [λψ] non-prime; ≡ derived or usual clause. Repeated identical prime shares valuation, k distinct primes give 2^k assignments. Define v:Σ→{0,1}; extend recursively by negation, material implication, biconditional equality and λ identity. Unique extension on finite well-founded decomposed trees by structural recursion, disjoint cases and assigned primes. PE-05 §3. Task: rigorous grammar/recursion proof and handling bound variable/equality syntax; no general acyclicity requirement for all graphs. Do not independently assign complex λ or inspect opaque quantifier internals under this skeleton.

### MF-05-04 — Tautology versus full logical validity [P,X,S]
Every truth-functional tautology valid in full interpretations respecting truth functions. Converse fails: ∀xP(x)→P(a) valid under standard first-order semantics with total denotation; skeleton A→B has countervaluation A=1,B=0 which no admissible first-order model realizes. PE-05 §§1,3. Task: prove abstraction valuation correspondence, conditions on full semantics and standard quantifier instantiation; distinguish SAT abstract countervaluation from genuine theory countermodel. General abstraction/refinement correctness not established by this example.

### MF-05-05 — Zalta's propositional T-schema theorem and proof defect [P,S,X]
Given identity valuation vbar([λφ])=vbar(φ), both implications [λφ]→φ, φ→[λφ] and biconditional [λφ]≡φ evaluate T for either Boolean value. General proof by arbitrary φ and valuation. PE-05 §4, manuscript pp.6–7. PE05-D1 printed false–false case says biconditional F; should T, local error visually confirmed previously in uploaded manuscript. Theorem under assumptions remains valid. Task: independently verify proof and scope, publisher version/erratum optional targeted future check, preserve original bad step and corrected proof. Do not claim original discovery or that publisher edition necessarily same. Distinguish theorem verification from trace verification.

### MF-05-06 — Unique identity Boolean function [P,X,F]
For any unary f:{0,1}→{0,1}, ∀b f(b)↔b=T iff f(0)=0 and f(1)=1. Four possible functions: constant 0, identity, negation, constant 1; only identity works. If λ content treated independently as atom t, p↔t false in (0,1),(1,0). Prior PE-05 §§5,8 enumeration. Task: verify necessary/sufficient condition and relation to fixed logical constants/substitution family MF-01-10; conditional theorem does not prove philosophical adequacy of the assumption. In nonclassical logic requires separate designated-value and connective analysis.

### MF-05-07 — Truth-functional normalization [D,P,C]
Define N(prime)=prime; N(¬A)=¬N(A); N(A→B)=N(A)→N(B); N([λA])=N(A). Extend derived connectives compositionally. For every finite decomposed formula A and common prime valuation v, vbar_λ(A)=vbar_0(N(A)). Provisional proof by structural induction; lambda case identity, other constructors preserve equality of child evaluations. PE-05 §5. Example N([λ(¬[λP]→Q)])=¬P→Q. Task: independently prove well-definedness, termination and preservation, then specify graph normalization with occurrence/provenance mapping. No full second-order conservativity theorem, no deletion inside opaque primes or belief/quotation/term contexts, no implication of intensional or epistemic identity.

### MF-05-08 — Finite grammar counts and regression [P,F]
For k=3 opaque distinct primes p,q,∀xP(x), two unary constructors ¬ and λ, one binary ordered →, grammar of trees depth≤d has F0=3, F(d+1)=3+2F(d)+F(d)^2 (disjoint root categories, no quotient by equivalence). F1=18,F2=363; 8 valuations each, 2,904 formula/valuation pairs. Previous JS evaluator found zero failures of equivalence or either implication; lambda branch returns child by definition. PE-05 §8. Task: prove counting recurrence, replay independent evaluator and corruption controls, distinguish identity-by-construction regression from proof of intended semantics. No quantifier evaluator or arbitrary second-order validity check.

### MF-05-09 — Constraint knowledge without content knowledge [P,X]
⊨_taut([λp]≡p) does not entail p or ¬p; both valuations p=0,1 satisfy schema. For K containing admissible models on both signs, biconditional true throughout while p independent. PE-05 §7. Task: verify relation to MF-06-06, separate relational knowledge from factual evaluation. Unconstrained truth attribute may disagree with content; if value unknown, no correspondence established merely by stored tag. No tautological truth schema supplies independent evidence for invertibility, etc.

### MF-05-10 — Self-support and semantic transparency boundary [C]
Candidate evidence maintenance must not admit p solely from True(p) if True(p) justified solely by p; transparent truth equivalence provides no independent seed. PE-05 §§7,9. Task: formalize support graph, seeded least fixed point and alternative justifications; prove no unsupported cyclic derivation under restricted rules, then compare TMS later. General cyclic graphs not automatically invalid; separate representational consistency and evidential sufficiency. No truth attribute itself self-certifies.

## 6. PE-06 — epistemic growth, discovery and independence

Source: [PE-06](PE-06-U13-surprises-in-logic.md), U13 Corcoran and Frank (2013), one-page abstract. Mathematical extensions below ours, not source's formal theory.

### MF-06-01 — Holder-relative discovery and epistemic event [D,C]
Candidate E_{a,t} explicit epistemic state, H_{a,t} recorded prior expectation when present, event e=(a,t,p,w,v) (holder, time, target, witness, verification) plus context/version and profile. Distinguish discovery, recognition, new hypothesis, verified counterexample, expectation mismatch, reinterpretation and revision. PE-06 §§3,10. Task: define typed event and novelty relative to a complete declared record scope; no inference to subjective surprise, no proof of objective novelty from absence of records, no single score. Open-world status and source identity required.

### MF-06-02 — Necessity versus certainty [D,X,C]
N_K(p) iff all M∈nonempty K satisfy p; Cert_{a,t}(p) represents recorded confidence/commitment (not factive knowledge unless explicitly defined). Neither Cert⇒N nor N⇒Cert follows without bridge axioms: confident contingent/false p, unrecognized tautology. PE-06 §4. Task: formalize attitude vs report vs verified knowledge; construct exact countermodels in chosen belief semantics after PE-07, qualify logical necessity vs modal metaphysical necessity. No assumption internal LLM confidence is observable or equivalent to certainty.

### MF-06-03 — Definitions, criteria, soundness and completeness [D,P,C]
For target property D(x) and total Boolean criterion C(x), C⇒D sufficient/sound, D⇒C necessary/complete, equivalence exact. If partial criterion returns PASS/FAIL/UNKNOWN, sound PASS⇒D; sound FAIL⇒¬D only if separately licensed; UNKNOWN licenses neither. This explicit partial refinement clarifies PE-06 §5. Task: formalize proof, countermodel and decision procedure contracts; separate completeness of criterion from termination or coverage. Directed cycle detection establishes structural cycle under carrier contract, not logical defect without semantic/domain correspondence. No general decision procedure from a definition.

### MF-06-04 — Closure and explicit verified consequence store [D,P]
Cn_K(Γ)={p:Γ⊨_K p}; E_t⊆Cn_K(Γ) for sound, scoped verified store (not arbitrary human beliefs). With Γ,K fixed and p∈Cn_K(Γ)\E_t, verified addition E_{t+1}=E_t∪{p} yields strict growth. PE-06 §7. Task: proof by set inclusion, formal distinction between theoretical closure and materialized/checkable consequences, explicit proof artifact changes even when p already in E_t. Soundness invariant conditional on checker and admitted scope. No presumption that complete closure finite or computable.

### MF-06-05 — Epistemic growth without model-set change [P]
If Γ⊨_K p, then Mod_K(Γ∪{p})=Mod_K(Γ), hence Cn_K(Γ∪{p})=Cn_K(Γ). Together with MF-06-04, explicit store can grow while semantic information order unchanged. Provisional proof via both model-set inclusions. PE-06 §7 and MF-01-02. Task: independently verify mathematical result and its epistemic interpretation; do not call this new theorem in literature or conclude every epistemic growth is psychological surprise. Fixed Γ,K and language essential; revisions separate.

### MF-06-06 — Semantic independence and witness characterization [D,P,X]
Indep_K(Γ,p) iff Γ⊭_K p and Γ⊭_K ¬p. In bivalent classical semantics equivalent to existence of M+,M−∈Mod_K(Γ) with M+⊨p, M−⊨¬p. Proof by definition of failure of universal entailment and classical negation. If Mod empty, both entailments vacuously hold, not independence. PE-06 §8, PE-01 §3. Task: verify equivalence and exact countermodels, compare proof-theoretic independence (needs soundness/completeness for equivalence), axiom independence, statistical independence and graph separation. "Hidden" means not previously recorded/established in scoped state, not actual absence in agent mind. No proof found or no edge not witness. Source's cited 2010 paper not read; do not attribute exact definition to it.

### MF-06-07 — Independent premise and information change [P]
If Indep_K(Γ,q), then ∅≠Mod_K(Γ∪{q})⊊Mod_K(Γ); positive witness remains, negative excluded. More generally strict subset iff some prior model violates q; nonempty iff some satisfies q. Therefore Cn grows strictly if q previously not entailed (q now entailed). PE-06 §7; generalized precision introduced in register. Adding a proposition whose negation entailed would make model set empty, not independent acquisition. Task: verify distinctions and later relate to contraction/revision without importing AGM before PE-08. Admission of new premise requires justification; narrowing model family not proof of actual truth.

### MF-06-08 — Four-variable experiment and bounded materialization [P,F]
Γ={a,a→b,b→c}, Boolean universe a,b,c,d, 16 valuations; exactly (1,1,1,0),(1,1,1,1) satisfy Γ. Adding c retains 2, adding d retains 1. d independence by both witnesses. Synchronous positive rules a→b,b→c seeded {a}: rounds 0 {a}, 1 {a,b}, 2 {a,b,c}, 3 unchanged. Previous PE-06 §9 execution. Task: reproduce independent enumeration and rule trace; prove fixed point scoped to these rules/atomic symbols, not closure over all formulas or completeness of arbitrary graph. Distinguish verified materialization and factual domain evidence.

### MF-06-09 — Finite positive fixed-point extension [C,P]
Formalize the generalization suggested by preceding example and PE-05 support concern: finite atom universe U and finite positive ground Horn rules with premises subset U and heads in U. F(X)=X∪{h: some licensed rule B→h has B⊆X}. Inflationary, monotone; from seeds S⊆U, iterates reach a fixed point with at most |U\S| strict growth steps, which is least fixed point containing S by induction. This general formulation/proof sketch is newly made explicit in register, not a result stated in source; prior example only. Task: independently prove monotonicity, termination, leastness and soundness relative to admitted rules; prove unseeded cycle cannot create support absent external sufficient rule or empty-body rule. Completeness limited to chosen Horn semantics, not all logic or real world. With inconsistent signed commitments or negation, separate semantics needed. Bounds count growth rounds, not wall time or backend performance.

### MF-06-10 — Discovery classification and graph emergence [C]
Candidate axes: materialized claim/proof/occurrence novelty, semantic model-set change, empirical acquisition, hypothesis generation, interpretation/profile revision and independent witness of non-entailment. PE-06 §§7–10. Conjecture/design problem: a typed provenance-aware graph with exact logical profiles and independent receipts can distinguish these cases and preserve scope across revision. Need precise state transition, observation, validity and coverage definitions before theorem statement. No claim all emergent relationships true, topology creates meaning, graph eliminates hallucinations, or finite bounded discovery guarantees improvement. Task: formalize minimal cross-domain examples and adverse cases, derive invariants for same-scope comparison, preserve termination separate from completeness. Reuse earlier S06/S08/S09/S10 caps only after review.

## 7. Dependency and proof-search queue

Logical dependencies are provisional; this is a later verification plan, not a new indefinite milestone programme. Each group can be closed with recorded dispositions; proof obligations that fail must be revised or excluded from accepted foundations. A later addition to register may depend on, refine or contradict an earlier item; preserve both versions and identify downstream users.

| Group | Entries / prerequisites | Suggested proof or literature verification target (not yet verified) |
|---|---|---|
| A Classical semantics | MF-01-01–07,09–11; MF-04-01–05 | Standard model theory, semantic consequence, soundness/completeness, arithmetic incompleteness; Tarski and Enderton; proof-theory exact assumptions |
| B Representation and interpretation | MF-01-12; MF-02-01–07,11; MF-03-01–04,07–09 | Formal syntax, substitution lemma, alpha conversion, model/graph homomorphisms or faithful encoding, typed affine quantities; semantic correspondence and counterexamples |
| C Pragmatics and belief | MF-02-08–10; MF-06-01–03 | Corcoran §9, modal/doxastic semantics, logical omniscience, distinction between reports and beliefs; wait for PE-07–12 |
| D Inference schemas and arithmetic | MF-03-04–06; MF-04-03–06 | First-order induction schema, full vs Henkin second-order semantics, proof checking, admissibility vs soundness |
| E Truth-functional formalism | MF-05-01–10 | Zalta source and proof correction; Enderton prime decomposition; truth-schema differences; structural recursion/induction; scope of normalization |
| F Epistemic information and discovery | MF-01-08; MF-06-04–10; MF-05-09–10 | Closure operators, model-set information order, hidden consequence/independence, finite positive Horn least fixed points, later belief revision/ATMS |
| G Cross-domain graph realization | MF-01-12; MF-02-11; MF-03-09; MF-04-06; MF-05-07,10; MF-06-09,10 | First choose precise mathematical structure and preservation claims, then prove encoding/decoding and transformation laws, counterexamples and scope; do not treat research goals as theorems |

ScholarGPT used in this consolidation for a bounded exact title/author search for Corcoran, Hidden consequence and hidden independence, the explicit 2010 reference in PE-06. Query returned zero exact records; this is a metadata retrieval gap, not evidence that the paper does not exist. Source citation remains Bulletin of Symbolic Logic 16 (2010), p.443, as reported in U13. Search later using alternate title forms or journal archive. No new corpus source selected, no external proof search completed. Previous PE bibliographic records remain source leads, not proof certification. The above queue intentionally includes familiar mathematics; later use ScholarGPT for exact source/proof lookup and independently assess applicability rather than require novelty.

### Shared finite witness ledger (previously executed, not rerun here)

| Prior PE | Recorded checks and exact scope | Register links |
|---|---|---|
| PE-01 | 4 Boolean valuations of p,q; material disjunction, two independence witnesses, MP | MF-01-04,05 |
| PE-02 | letter type/occurrence/copy counts; all 64 directed graphs; 4 Moore valuations; affine arithmetic | MF-02-05,06,07,10 |
| PE-03 | 8 valuations p,q,r; 2-object capture example; 27 binding assignments, 6 distinct | MF-03-03,04,08 |
| PE-04 | 4 Boolean valuations; 4 two-object successor functions | MF-04-02,03 |
| PE-05 | 363 trees × 8 valuations; four unary functions; four independent labels | MF-05-05,06,08 |
| PE-06 | 16 valuations; 3 synchronous rounds; 4 p,q valuations for material implication | MF-06-08,09; MF-01-01 |

The original PE records provide reconstruction algorithms; these are synthetic scoped computations, not repository tests, machine-checked general proofs or independent empirical support of philosophical claims. Replay and independent oracle review deferred.

## 8. Qualification gate and future maintenance

For each future PE source, append new MF-XX-YY entries (XX PE number, YY stable within source), or explicitly cross-reference existing IDs and note a new source locator or qualification. Include elementary definitions/results, standard theorems, counterexamples, conjectures and formalizable engineering goals. Do not omit known mathematics because it seems trivial or already published. Keep this one consolidated file as the canonical mathematical research register; source-level PE records retain detailed provenance. If a later theorem contradicts a prior one, record discrepancy and profile assumptions, do not erase. Update proof dependencies and affected conclusions.

After both PE batches: reconcile competing terminology and formal models, refine literature-review scope and then carry out literature review as authorized. After literature review: freeze a finite list of foundation candidates, assign verification order from dependencies, specify assumptions and exact mathematical claims, independently search proof literature or construct self-contained proofs, attempt countermodels and qualify results. For machine-checking, choose a suitable proof assistant/solver only after formal language and proof obligations known; no requirement that all conceptual claims be mechanized. A failed proof search gives OPEN/BLOCKED, not theorem refutation. A countermodel must satisfy stated premises and intended profile. Record evidence and independent reviewer, retain uncertainty and explicit limitations. Verification must cover both statement and proof, and any translation to implementation requires its own soundness/correspondence checks. Do not silently use provisional MF items as established foundations. No indefinite expansion: owner approves finite campaign, per-item bounded disposition, unresolved items excluded from mandatory foundation or explicitly deferred.

**Historical revision-1 stop:** PE-01..06 extracted before PE-07; no final proof qualification performed. See revision-2 stop below.

## 9. PE-07 — Knowledge, belief and limited inference

Source: [PE-07](PE-07-U22-reasoning-about-knowledge-and-belief.md), U22 McArthur (1988), pp.223–243, DOI 10.1111/j.1467-8640.1988.tb00278.x. All entries PENDING; source-reported results are later proof-search targets. Prior entries remain unchanged except register header/current stop and crosswalk.

### MF-07-01 — Objective/subjective languages and explicit belief [D,C]
Objective A describes world, BA belief; subjective A expresses agent theory and BA meta-belief. Modal B(A) vs syntactic bel(a,⌜A⌝) typed distinct. Candidate separate base B0, implicit Der_R(B0), actual materialized E_t and factual truth. PE-07 §§1,2.1,3. Task: formalize translation and holder/context scope; preserve quotation and distinguish stored claims from causal use or actual cognition. Depends MF-02-01/02, MF-06-01/04.

### MF-07-02 — Kripke belief semantics and closure [D,P]
M=(W,R,V), Acc(w)={u:wRu}, w⊨BA iff every u∈Acc(w) satisfies A. Classical connectives, nonempty W, potentially empty Acc. B_w={A: w⊨BA}. Valid formulas in B_w; Γ⊆B_w and Γ⊨A imply A∈B_w (scope includes accessible models). Logical equivalents same belief. If Bp and B¬p, Acc empty in classical bivalent worlds, so all Bq vacuous; seriality prevents both. If accessible worlds disagree on p then ¬Bp∧¬B¬p possible: complete worlds not complete belief. PE-07 §2.4. Task: proof and exact relation to Cn, distinguish truth and membership. MF-01-02/03, MF-04-05, MF-06-06.

### MF-07-03 — Normal modal logic and necessitation [S,P]
K axioms classical tautologies, B(A→D)→(BA→BD), MP, necessitation ⊢A⇒⊢BA (theorems, not arbitrary local premises). Source p.225 soundness/completeness wrt arbitrary frames, T/S4/S5 extensions. Distribution sound by evaluating at common successors; necessitation by global validity. Task: retrieve proofs of soundness/completeness and exact restrictions, distinguish local consequence and theorem necessitation. No proof of completeness here. MF-04-01/04, MF-07-02.

### MF-07-04 — Frame correspondences [S,P,X,F]
Frame-wide validity for all valuations: BA→A iff reflexivity; BA→¬B¬A iff seriality; BA→BBA iff transitivity; ¬BA→B¬BA iff Euclidean (wRu∧wRv⇒uRv). Proof sketches and countervaluations PE-07 §2.1. T=K+factivity, S4=T+positive introspection, S5 equivalence; source weak S4 transitive, weak S5 transitive/Euclidean, weak S5+D serial/transitive/Euclidean (KD45). D not factivity. Executed 512 frames ×8 valuations ×3 worlds=12,288 triples; counts 64/343/171/39 for properties, zero correspondence mismatches. Task: independently prove correspondences and calculus completeness separately; replay finite oracle; no general inference across arbitrary graph edges. MF-02-07, MF-01-11.

### MF-07-05 — Constant-domain quantifiers and Barcan [S,P,X]
Under fixed nonempty D, fixed assignments across accessible worlds and stated first-order modal semantics, ∀x BA↔B∀x A by commuting universal quantifiers. Source gives forward Barcan formula; converse ours. No rule B P(a)⇒B∀xP(x) without exhaustiveness. Task: prove, identify exact Barcan/converse naming and varying-domain semantics/countermodels; keep object-domain coverage distinct from stored names. PE-07 §2.2; MF-01-09, MF-03-05.

### MF-07-06 — Opaque identity and uniform witnesses [P,X,C]
Actual co-denotation t1=t2 not enough for substitution inside B if descriptions world-varying. Example D={0,1}, equal at w, differ at accessible u where P only 0. Countermodel explicitly changes rigid-function assumptions. Rigid co-denotation over successors plus capture-safe extensional context may suffice; awareness contexts differ. B∃x(t=x) true but ∃xB(t=x) false if t=0,1 in two accessible worlds with common assignment domain. B(t=t) doesn't supply rigid value witness. PE-07 §2.3. Task: formalize de re/de dicto, free variable binding, uniform witness and task-relative knowledge; no universal equivalence between actual equality and epistemic substitution. MF-02-02/03, MF-03-04, MF-07-05.

### MF-07-07 — Multiple agents and common knowledge [D,P,S]
R_union=∪_i R_i; E A universal over union successors; C A universal over R_union* reachable worlds (explicit reflexive closure). C A iff ∀n≥0 E^n A, E^0 A=A; with reflexive relations can use n≥1. Proof via path length induction. Finite exact model permits graph reachability checking, not completeness of real-world possibilities. PE-07 §2.2. Task: verify source convention, original common knowledge theorem and reachability algorithm, fixed-point characterization if selected; separate joint belief from source graph connectivity. MF-01-11, MF-06-09.

### MF-07-08 — Modal validity reduction and complexity qualifications [P,S]
Normal K validity BΓ→BA iff Γ→A (finite conjunction; unrestricted frames; proof via singleton-successor fresh root above countermodel). Survey p.228 reports single-agent S5 coNP-complete validity, K/T/S4 and general multi-agent S5 PSPACE-complete, common knowledge versions EXPTIME-complete, full quantified fragments undecidable; verify exact source reductions and classes. **PE07-D1:** p.228 printed NP-complete⇒PSPACE-complete unsupported; NP⊆PSPACE known, NP=PSPACE open. Under polynomial reductions NP-complete problem PSPACE-complete iff NP=PSPACE. Prove via reductions; cite SEP Computability and Complexity, retrieve exact primary complexity proofs later. Completeness not unconditional exponential time lower bound or typical runtime. Undecidability=no general total effective decider, not every input impossible. PE-07 §2.4. MF-01-03, MF-06-03.

### MF-07-09 — Quotation and self-reference metatheorems [D,S,C]
Quoted formula name term not formula; outside quantifier doesn't bind within quotation without defined quasiquotation/substitution. KMP over bel names requires licensed axioms. Source §3.1–3.2 reports Montague arithmetic+unrestricted knowledge schemata inconsistency, Thomason belief collapse, des Rivières/Levesque consistency of restricted modal translation, Perlis qualified/unqualified asserted substitution and restricted necessitation/factivity consistency results. Exact statements and proof hypotheses (Q, naming/diagonalization, rule/axiom internalization, full formula quantification) recorded PE-07 §3, retrieve original proofs. Do not treat all self-reference or graph cycles as inconsistent. Candidate language-level boundary and restricted substitution proof obligation. MF-02-02/03, MF-03-04/05, MF-05-01/02/10.

### MF-07-10 — Bounded inference and actual computation [D,P,C]
For sound checked procedure with fixed R, E_t⊆Der_R(Γ); bounded failure entails only no returned checked proof under declared procedure/budget, not Γ⊭p or ¬Bp. Arbitrary truncated acceptance relation need not satisfy structural logic laws or independently specified semantics. Source p.233; our qualification. Task: prove soundness of bounded checker, define deterministic resource contract and stop statuses; check invariance and any claimed closure separately. Naive branching on n binary disjunctions up to 2^n (source p.230); proof of count only, not inevitable lower bound. MF-06-03/04/09, MF-04-06.

### MF-07-11 — Four-support algebra and information order [D,P]
Values (t,f)∈{0,1}², neg swaps, conjunction=(t∧t',f∨f'), disjunction=(t∨t',f∧f'), material arrow=¬A∨D. Distinguish information order coordinatewise ≤ (neither bottom,both top) vs truth order t↑,f↓. Operations monotone in info order by Boolean monotonicity/swap. Source p.234 connective clauses; lattice reconstruction ours. Task: verify algebra/lattice laws, source Dunn/Belnap proof references and semantics vs evidence ledger; no adoption of general paraconsistent logic. MF-02-04, MF-05-10.

### MF-07-12 — Tautological entailment and duality [D,P,S]
A⇒te D iff tA⇒tD and fD⇒fA for all situations. Source says equivalent conditions. Our provisional proof: transform atomic (t,f)→(1−f,1−t); by structural induction ¬,∧,∨ commute with transformation. Hence counterexample to one condition dualizes to other, if unrestricted valuation family closed under dualization. Task: prove, verify exact language and source TE logic; restricted models may break equivalence. Source CNF product-size algorithm, unrestricted coNP-completeness and conversion blowup, quantified TE undecidability require later proof lookup. PE-07 §4.1. MF-04-01, MF-05-03, MF-07-11.

### MF-07-13 — Nonexplosion and failure of material MP [P,X,F]
p=(0,0) yields no t-support for p∨¬p; p=(1,1),q=(0,0) gives t(p∧¬p)=1,tq=0 and t(p∧(p→q))=1,tq=0. q=(0,1) also witness. Exhausted four values/sixteen pairs; exactly two ordered counterpairs for explosion and MP, one excluded-middle value. A∧(A→D)⇒te D∨(A∧¬A) via positive Boolean calculation and duality. Task: verify all clauses and general formula substitution; distinguish external licensed Horn rule from formula arrow; reject inference that consistency alone restores all classical tautologies in incomplete situations. PE-07 §4.1–4.2; MF-03-03, MF-04-02, MF-07-12.

### MF-07-14 — Weak modal situations, awareness and nesting [D,S,C]
Levesque nonnested BA positive iff all accessible situations tA, negative iff not positive; validity over classical worlds; source BA→BD valid iff A⇒te D and reports sound/complete axioms (conjunctivity, disjunction, double negation etc.). Lakemeyer separate R+,R− for t(BA)=∀R+ tA, f(BA)=∃R− not tA; source restricted transitivity/complexity and negative introspection consequences. Fagin/Halpern partial awareness case. Task: retrieve exact proofs and nesting conditions, verify no accidental return of omniscience at metalevel. PE-07 §4.1, MF-07-03/04/11/12.

### MF-07-15 — Compatible situations and uniform quantification [D,P,X,S]
For compatible set S of situations same domain/functions, atom t iff every s supports, t(A∧D) conjunctwise, t(A∨D) via S1∪S2=S covering subsets; dual negative rules and neg swap. Positive ∃x A iff some common d supports A over S. ∀s∃d differs from ∃d∀s: D={a,b}, situations P(a) only/P(b) only, distributed disjunction supported but no common witness. Source Patel-Schneider p.236: t/f/tf entailments distinct, t-entailment decidable with exponential algorithm, prenex equivalence limits (some no prenex form conjecture). Lakemeyer restricts unusual quantifiers to belief contexts; Frisch restricted syntax. Task: verify full set-support clauses incl empty subset convention, quantifier rules, prenex counterexamples, decidability proofs; no claim exact full algorithm here. PE-07 §4.1, MF-07-05/06.

### MF-07-16 — Belief cells and scoped conjunction [D,P,X,F]
B A iff ∃nonempty cell C_j ∀s∈C_j tA, each s incomplete consistent. B(p∧(p→q))⇒Bq by per-situation consistency and material arrow, but Bp∧B(p→q)⇏Bq across cells. C1 p true,q missing; C2 p false,q false yields Bp,B(p→q),B¬p true; Bq and joint belief false. Prior current-turn execution. B(p∧¬p) impossible, Bp∧B¬p possible. Task: verify source resolution+TE characterization for satisfiable A, exact closure/normal form, complexity, quantifier/nesting limits; formalize compatibility and safe context merger later, no global consistency from local consistency. PE-07 §4.2, MF-01-05, MF-02-07, MF-07-13.

### MF-07-17 — Sentence semantics, deduction and awareness [D,P,S,C]
Membership BA iff A∈S; deduction model (B0,R), Der_R(B0), complete classical R yields matching model consequences (nested rules qualified, source p.239). Explicit belief BA iff A in Awareness(w) and all R successors satisfy A. A=p,D=¬¬p, awareness only p, all successors p true: implicit equivalent, explicit distinguishable. Neighborhood N(w)⊆P(W), BA iff truth set of A in N(w), preserves equivalence but normal closure needs extra axioms. Task: prove exact preservation/limits, compare possible-world extensional proposition vs intensional identity and language/semantics axes. PE-07 §4.3, MF-02-03, MF-06-04.

### MF-07-18 — Stable-expansion equation and nonmonotonicity [D,S,C]
Moore T=Cn_prop(KB∪{BA:A∈T}∪{¬BA:A∉T}); modal subformulas treated propositionally, full language, ideal introspection, not least Horn fixed point. Source reports grounded/stable distinction, weak S5 equivalent characterization, S5 rooted knowing-only, O operator, nonmonotonic base change vs monotonic objective entailment. Task: retrieve exact definitions and proofs (Moore 1983, Konolige, Halpern/Moses, Levesque), establish existence/uniqueness/consistent expansion assumptions, skeptical vs credulous admission nonvacuously. Scoped only-belief must not imply global closed world. PE-07 §5, MF-06-07/09.

### MF-07-19 — Stable expansion counterexamples and projected reducts [S,P,F,X]
Source KB1={Bp∨Bq} no expansion; KB2={Bp∨q,Bq∨p} alternatives p only/q only; KB3={¬Bp→q,Bp→p} alternatives incl self-supported p; source strongly grounded variant restricts circular derivation. Our executed finite projection: guess bp,bq, enumerate p,q models satisfying KB at guess; retain iff entailment bits match guess. Results none, two, two; p base only (1,0), p∧q only (1,1), demonstrating removal of ¬Bq in restricted projection. Not full nested expansion proof. Task: verify actual stable expansions and grounding theorems in full language; avoid vacuous skeptical inference for zero expansions; distinguish alternative contexts and independence. PE-07 §§5,8, MF-05-10, MF-07-18.

### MF-07-20 — State-to-world correspondence via histories [D,P,C]
H admissible histories, g:H→Q state map, H_s={h:g(h)=s}. State guarantees A iff H_s⊆{h:A(h)}. If H_s nonempty and two histories differ on A, state alone not sufficient; actual history membership and exhaustive admissible model coverage necessary for factual claim. Source Rosenschein discussion p.242; formalization ours. Task: proof of equivalence/independence and future soundness of abstraction/state correspondence, no guarantee merely from graph state or observation. PE-07 §6, MF-01-02, MF-02-11, MF-06-06.

### MF-07-21 — Epistemic profile separation and qualified graph realization [C]
Candidate architecture-neutral relation contracts for world accessibility, partial support, cell membership, awareness, syntactic derivability, only-belief and actual verification. No forced single semantics or universal edge closure. Task: define typed encoding/decoding and prove soundness/reflection of selected inference fragment and context identities, with countermodels to mixed-profile inference; preserve unknown, conflict, authority and bound status independently. PE-07 §§7,9; MF-01-12, MF-03-09, MF-04-06, MF-06-10. No implementation requirement or claim reduces hallucinations.

### PE-07 proof queue and evidence ledger

Extend groups A (modal and quantifier semantics MF-07-02–08), B/D (quotation, profiles, bounded deduction MF-07-01,09–10), C/E (partial support and belief MF-07-11–17), F (stable expansions and history MF-07-18–20), G (representation MF-07-21). Original source references in PE-07; exact primary proofs pending. All source-reported results, including older complexity claims and consistency theorems, remain pending even if standard. Previous 58 entries not qualified or silently changed. Executed current checks: 12,288 frame/valuation/world triples; 16 signed-support pairs; two cells; uniform-witness construction; five four-guess reducts each at most four object valuations per guess. Proof scope and reproducibility in PE-07 §8. No general modal solver, theorem checker or TMS tests. Source defect PE07-D1 qualified as unsupported open-equivalence assertion, not known false via separation.

**Historical stop (revision 2):** PE-01..07 extracted, next PE-08. All 79 grouped MF entries pending final qualification. Extend same register with each subsequent PE; no actual literature review or mathematical qualification campaign started.

## 10. PE-08 — Contraction, revision and choice orderliness

Source: [PE-08](PE-08-U21-contraction-and-revision-functions.md), U21 Alchourrón and Makinson (1982), Theoria 48:14–37. All PENDING. Distinguish 1982 single-choice/meet results from later AGM. Source proof sketches plus our extensions, not new accepted foundations.

### MF-08-01 — Abstract consequence and expansion [D,P]
Cn extensive, idempotent, monotone; T=Cn(T), base A with T=Cn(A). Cn(Cn(A)∪{x})=Cn(A∪{x}) by both inclusions. Expansion respects equal base closures. §1 pp.15–16. Task: formalize closure operator and intersection of closed sets, verify equivalence with model semantics MF-01-02. No automatic contraction commutation.

### MF-08-02 — Classical consequence assumptions [D,P,S]
From source §2 compactness, includes tautological implication, disjunction of premises: A+x⊢y and A+z⊢y⇒A+(x∨z)⊢y. Conditionalization A+x⊢y iff A⊢x→y by cases x,¬x; contraposition A+x⊢y iff A+¬y⊢¬x. Task: prove exact consequences and compactness role; compare weak profiles MF-07-11/13. No unrestricted reuse for paraconsistent or modal logic.

### MF-08-03 — Remainder family and existence [D,P,S]
A⊥x maximal B⊆A with x∉Cn(B). Compactness gives chain-union nonentailment, hence Zorn maximal extension for any nonentailing subset; finite case direct. Nonempty iff x∉Cn(∅); if A⊬x sole remainder A. Closed theory remainder closed (Cn(B)⊆T, maximality). Source §1. Task: independently prove and distinguish inclusion maximal from cardinality optimum, no effective enumeration theorem for infinite theories.

### MF-08-04 — Meet and choice operators; equivalence [D,P]
m_A(x)=intersection of nonempty family; c_A(x)=γ(A⊥x) selected member; empty family convention return A. m⊆c⊆A. Right equivalence via same remainder family; choice same family even if targets not equivalent. Left equivalence for theories trivial equality, fails for bases. Source §1. Task: proof, qualify empty case not success, stable policy and scope. No later partial-meet operator adopted.

### MF-08-05 — Levi revision and consistent expansion [D,P]
r_A(x)=Cn(c_A(¬x)∪{x}), meet analog. Right equivalence under classical negation; if ¬x∉Cn(A), ordinary expansion. Source §§1,6. Task: verify identity, distinguish adding x and adding negated old claim; possible other incompatible replacements. Closure/factual admission separate. MF-06-07.

### MF-08-06 — Full-meet base collapse [X,P]
A={p,q,r}, x=(p∧q)∨(p∧r)∨(q∧r): all pairs entail x, no singleton does, remainders three singletons, full meet ∅. Source §2 abstract example; our concrete realization previously R4 checked. Task: reproduce, prove information loss and relation to source's normative criticism; no universal failure claim for partial meet. Cardinality vs inclusion maximal example A={p,q,r}, x=p∧(q∨r), remainders {p},{q,r}.

### MF-08-07 — Meet contraction/revision collapse on theories [S,P,F]
Obs2.1 m_T(x)=T∩Cn(¬x) if x∈T, else T. Proof via extending {x∨¬u} when u not consequence of ¬x, converse by maximality and disjunction. Obs2.2 conflict ¬x∈T⇒meet revision=Cn(x), else expansion. PE-08 §2 proof details. 256 finite theory-target pairs zero mismatches. Task: independent general proof and edge cases, no assumption all information discarded. Example T=Cn(p,q), revise ¬p, q no longer entailed.

### MF-08-08 — Choice retention and completeness creation [S,P,X,F]
Obs3.1 x∈T⇒for every w, x∨w∈c_T(x) or x∨¬w∈c_T(x). Proof maximality/disjunction. Obs3.2 ¬x∈T⇒r_T(x) complete, possibly inconsistent if x inconsistent; 6.1 ensures consistency for consistent x. Obs7.1 preserves consistent completeness under consistent input. Source §3,7. Task: prove, qualify model existence and completeness vs knowledge of actual world; finite oracle checks conflict revised nonempty model set singleton. T=Cn(p), revise ¬p decides q though previously independent. Not an endorsement of arbitrary theory completion.

### MF-08-09 — Irredundant bases and left-equivalence failure [D,P,X,C]
A irredundant iff a∉Cn(A\{a}) all a. {p,q} and {p∧q} generate same theory, contract p gives {q} vs ∅, revise ¬p differs. Source §3 conjectures utility of irredundant/near-irredundant bases; no exact criterion for near or proof of epistemic adequacy. Task: distinguish independent support and redundancy, formalize base identity and transformation with evidence lineage, no deleting duplicate corroboration solely by logic.

### MF-08-10 — Permutability and closure-order counterexamples [S,P,X]
Obs4.1 B∈A⊥¬x⇒B+x∈(A+x)⊥¬x; converse for B⊆A,x∉A. Conditionalization adding x preserves nonentailment of ¬x, maximality. Permutable if c_A(¬x)+x=c_{A+x}(¬x); not automatic (A={p,q}, x=¬(p∧q), choose different corresponding remainders). If ¬x∈A, closing A+x first yields L, destroys base distinctions; c_L(¬x) fixed independent of original A. Task: prove and specify global policy across bases, distinguish contraction before/after expansion and closure. Source §4.

### MF-08-11 — Contraction postulates and recovery boundary [S,P,X,F]
§5 success (non-theorem x not entailed), inclusion, vacuity (x not entailed), recovery x∈A⇒A⊆Cn(c_A(x)+x), right equivalence. First, second, third modified, fifth arbitrary bases; recovery theory and irredundant base for explicit x (then c=A\{x}). Obs7.2 full equality T=Cn(B+x) for x∈T,B∈T⊥x. Generalized recovery for entailed but nonmember x fails {p,q}, target p∨q, remainder ∅. Arbitrary redundant base {p,p∧q}, contract p fails recovery. 11,672 finite base-target-remainder cases, 536 recovery failures arbitrary, zero irredundant on original explicit-membership postulate, zero success mismatch. Task: prove exact membership restriction, compare later postulates separately, no general epistemic optimum. PE-08 §§5,7,10.

### MF-08-12 — Revision minimal and supplementary postulates [S,P,X,F]
§6 R1 if ¬x∉Cn(A) expansion; R2 x∈r_A(x); R3 consistent A and A⊢x⇒r_A(x)=Cn(A); R4 right equivalence. R5 r_A(x∧y)⊆Cn(r_A(x)+y); R6 if ¬y∉r_A(x), converse inclusion. Both fail even consistent irredundant base. Executed witness A masks {7,11,13}, x14,y6, choice {7,11} vs {7,13} (distinct families), revised masks 2,4, right side 2; neither theory contains other, R6 premise true. See PE-08 §10 for full decode. Task: prove minimal laws and independently replay witness, distinguish expansion on revised theory vs iterated revision.

### MF-08-13 — Revision consistency and same-input idempotence [S,P,F]
Obs6.1 consistent x⇒r_A(x) consistent, any A. Proof via conditionalization and contraction success. Obs6.2 r_{r_A(x)}(x)=r_A(x), if x consistent use closed consistent output and success, else L. No general commutativity/termination. Finite 256 theory-target cases tested consistency for each remainder. Task: verify exact convention and proof, distinguish inconsistent request from supported claim; no factual truth guarantee.

### MF-08-14 — Gärdenfors identity and operator recoverability [S,P,F]
Obs6.3 c_A(x)=A∩r_A(¬x). Forward by Levi; reverse by maximality, contraposition and disjunction. Thus same associated revision function on all targets for fixed A⇒same contraction. 11,672 finite cases zero mismatch. Source §6. Task: proof, exact source nomenclature vs later Harper identity literature, distinguish operator recoverability and recovery of single prior base/history. No claim for arbitrary meet or alternate profiles.

### MF-08-15 — Orderliness as choice preference [D,P,C]
§7 c orderly over A iff partial order ≼ on P(A) with B≼c_A(x) for B∈A⊥x; weak orderliness requires only antisymmetry. Selected member greatest in family. Candidate graph construction: vertices remainders, strict edge from alternative to selected if distinct. Finite constraints realizable by partial order iff acyclic (transitive/reflexive reachability). Task: proof, finite cycle witness and scoped policy completeness; no edge semantics inferred from topology, no numerical distance or risk probability. Our graph theorem extends source formal order construction.

### MF-08-16 — Reciprocal admissibility and orderly contraction laws [S,P]
Obs7.3 C_x∈T⊥y and C_y∈T⊥x⇒C_x=C_y; 7.4 C_x⊬y,C_y⊬x⇒equality; 7.5 x⊢y,C_x⊬y⇒equality. Fixed closed T, orderly c; 7.4 uses 7.2 recovery. Task: independent proof, principal/limiting cases, distinguish base from theory. Source §7. MF-08-11,15.

### MF-08-17 — Orderly revision laws [S,P]
Obs7.6 R_x∩R_y⊆R_{x∨y}; 7.7 R_{x∧y}⊆Cn(R_x+y); 7.8 if ¬y∉R_x then converse; 7.9 y∈R_x⇒R_x=R_{x∧y}; 7.10 x∈R_y,y∈R_x⇒R_x=R_y. Fixed theory and orderly choice; notation R_x=r_T(x). Proof reconstructions PE-08 §7. Task: check all with inconsistency limits, no claim over bases or changing T. MF-08-12,16.

### MF-08-18 — Orderliness equivalence theorem and proof dependency [S,P,F]
Source §8 observations 8.1–6: orderliness⇔weak⇔each 7.3–7.10⇔decomposition C_{x∧y}∈{C_x,C_y} on closed T. Construct order via equality or membership B∈T⊥x, D=C_x; transitivity proof uses 7.2/7.5 and decomposition-style conjunction. Source proofs summarized PE-08 §8. Task: independently reconstruct all implications, including 8.3/8.4 and limiting cases; compare exact 1982 theorem, no generalization to arbitrary bases. Finite 113 policies test §10.

### MF-08-19 — Completion of abbreviated decomposition arguments [P]
Our detailed proof of 8.5: 7.6 and 6.3 give C_x∩C_y⊆D=C_{x∧y}; if neither included in D choose u,v respectively outside D, u∨v in D since both closed; maximality and disjunction yield contradiction. One included, strict inclusion entails x or y by maximality, recovery gives both, contradiction. Principal case x,y∈T non-theorems; absent/theorem cases handled separately. 8.6: x⊢y,C_x⊬y; x≡(x∨¬y)∧y; decomposition gives C_y or C_{x∨¬y}; since C_x+y⊢x, C_x⊢y→x≡x∨¬y, excludes latter by success (theorem case c=T). Full proof PE-08 §8. Task: independent review, formalize conditionalization and exact consequence-equivalence, preserve source sketches vs our completed details.

### MF-08-20 — Proper-range ordering uniqueness [S,P]
PR={C_x:C_x⊂T}; Obs9.1 any antisymmetric relation meeting choice constraints connected on PR; use both proper choices in remainder family for x∧y and decomposition. Obs9.2 all such relations coincide on PR×PR by intersecting them and connectedness. Total order on proper range under orderly conditions, not unique order on whole powerset or numerical cost. Task: reconstruct proofs including self-comparisons, verify uniqueness only scoped range; no exhaustive uniqueness test executed. Source §9 pp.36–37.

### MF-08-21 — Finite Boolean-model remainder representation [D,P,F]
Full Boolean algebra of n valuations (all subsets definable), T_m={x:m⊆x}. If m⊆x and x not universal, remainder model sets m∪{v} for v∉x, exactly one extra witness by minimal enlargement. Nonentailment no-op, theorem no family convention no-op. Intersection theories corresponds union models. 2 atoms 4 worlds 16 masks, 256 theory-target pairs, zero mismatch of meet formulas, recovery and consistency; conflicting consistent revision singleton. Task: prove finite representation, verify reverse inclusion and scope (all subsets definable), no use for arbitrary infinite or incomplete model family. PE-08 §10A.

### MF-08-22 — Finite choice policy and postulate enumeration [F,P]
For 15 consistent theories on two atoms, enumerate policies on distinct effective remainder families. 113 policies, 41 orderly, 72 nonorderly, nine conditions 7.3–7.10 and decomposition: 1017 aggregate comparisons, no mismatches. 4 one-world theories each 24 policies, 6 orderly, due to 3 alternative worlds and 3! rankings. 6 two-world ×2, 4 three-world ×1, universe ×1. Inconsistent theory excluded from policy campaign. Separate 11,672 base-target-remainder cases on ≤3 formula classes excluding tautology incl inconsistent. Reproduction algorithm PE-08 §10. Task: replay independently, verify enumeration coverage and no misuse of counts as frequencies, not proof of general source theorems.

### MF-08-23 — Minimal support / hitting-set duality [D,P,C]
Our extension: S_A(x) all inclusion-minimal U⊆A with U⊢x. For compact monotone Cn (finite A sufficient), entailing B contains minimal support by finite witness. For D⊆A, A\D⊬x iff D hits every U∈S_A(x). Complements of maximal nonentailing subsets exactly minimal hitting sets by reversed inclusion. Theorem target empty support edge ⇒ no hitting set, nonentailed target empty family ⇒ unique minimal hitting set ∅. Task: prove formally, compare diagnosis/TMS proofs later; no assertion partial known supports complete. Protected premises and removal authority define restricted feasibility; graph hyperedge AND vs OR supports, duplicate provenance, alternate proofs need exact semantic encoding. PE-08 §11. MF-01-12, MF-05-10, MF-06-09.

### MF-08-24 — Revision as authorized state transformation [C]
Candidate separate immutable source/evidence archive, explicit admitted base version, derived closure/materialization, selection policy, assumptions and receipt. Contraction target withdrawal not assertion of negation; expansion/revision changes theory but doesn't rewrite world or evidence, alternative supports may survive. Candidate prove scoped soundness of support invalidation and context merging, preservation of unaffected warranted claims, provenance replay, failure dispositions, no automatic monotonicity across revision. Need precise profile and policy before theorem, no implementation selected. PE-08 §12, MF-02-11, MF-06-10, MF-07-16/18–21.

### PE-08 proof queue and evidence ledger

Extend group A with MF-08-01–03; group F with MF-08-04–14,16–22 (theory/base change, recovery, consistency, source orderliness and equivalence proofs); group G with MF-08-15,23–24 (graph constraint and support representation, authorized revision); connect C belief profiles and D inference rules with MF-08-02. Later proof literature: source itself, exact subsequent AGM and Harper terminology, compactness/Zorn, minimal hitting sets and diagnosis/TMS only when authorized; no claim independently examined today. Independent proof sketches 8.5/8.6 and new support theorem pending. Finite checks as in PE-08 §10, no general proof or production test. Retain source conjecture of irredundant base adequacy as conjecture, not verified. Prior entries unchanged.

**Historical stop (revision 3):** PE-01..08 extracted, next PE-09. All 103 grouped MF entries pending final qualification. Extend same register after every subsequent PE; no actual literature review or mathematical qualification campaign started.

## 11. PE-09 — Truth maintenance, environments and contextual dependencies

Source: [PE-09](PE-09-U30-using-truth-maintenance-systems.md), U30 Stanojević, Vraneš and Velašević (1994), IEEE Expert 9(6):46–56, DOI 10.1109/64.363270. All PENDING. Source tutorial not full proof of original JTMS/ATMS/LTMS algorithms. Distinguish our formalization, source claims, independently executed finite tests and prospective proof tasks.

### MF-09-01 — Solver/maintenance responsibility and context identity [D,C]
Source pp.46–48 Figs.1–2: knowledge base, inference engine, working memory, TMS. Candidate fixed profile P,R and environment E, context K(E)=(E,D_R(E),profile/version); E alone identifies context only if background/rules fixed. Node datum not same as source token, claim, proof or actual truth. Task: typed relation and authority contracts, version/holder/occurrence distinctions, prove representation adequacy and independent receipt correspondence. MF-02-01/11, MF-07-01/20, MF-08-24.

### MF-09-02 — Finite CSP feasibility and allocation count [D,P,F]
For domains D_i and constraints C_j, feasible assignment in ∏D_i satisfies all C_j; exhaustive enumeration finite if domains finite and constraints decidable. Source Fig.3 counts 48 complete allocations, 6 satisficing. Our conditional reconstruction 3!×2^3=48, 2 host allocations ×3 precedence-respecting orders=6; exact tree not independently enumerated. Feasibility not optimality, no claim TMS solves undecidability. Task: verify combinatorial encoding/constraints and distinguish search scope/cost. PE-09 §2.

### MF-09-03 — JTMS inlist/outlist activation [D,P,C]
j=(h,I,O) active in S iff I⊆S and O∩S=∅; alternatives OR, list members jointly required. Premise both lists empty, source defaults outlist nonempty. Local supportedness equation S=F_J(S)={h: some active j for h}, our normalized finite criterion not full JTMS semantics. OUT not logical ¬h, depends on current context; activation generally nonmonotone when outlists used. Task: specify foundedness, external assumption choices and status semantics; do not generalize positive fixed point to nonmonotone rules. PE-09 §§3–4. MF-06-09, MF-07-13/18.

### MF-09-04 — Supported fixed point versus foundedness [X,P,F]
No seeds u←v,v←u yields local solutions ∅ and {u,v}, latter unsupported in least positive closure. a←OUT a no local solution; mutual defaults a←OUT b,b←OUT a yield {a},{b}. Exhaustive 4,2,4 subsets respectively. Task: formalize local equation vs grounded/stable JTMS semantics, exact cycle behavior, existence and uniqueness restrictions; no claim all JTMS permit self-support. PE-09 §4. MF-05-10, MF-06-09, MF-07-18/19.

### MF-09-05 — Day-scheduler context trace [F,D]
Source pp.50–51 normalized A←OUT B,C←OUT D,E←OUT F; G←A,C; H←E,G. Then I←C,X premise,D←X,J←D,E. Then K←J,F←X,L←F. Exhaustively test 2^13 IN assignments per snapshot: unique IN {A,C,E,G,H}, {A,D,E,J,X}, {A,D,F,L,X}. Exact scopes and lists PE-09 §3,9A. Task: replay, compare actual JTMS backtracking algorithms later, separate observations and changed constraints; not full transition/algorithm proof.

### MF-09-06 — Affected frontier and dependency-directed backtracking [C,P]
Reverse justification incidence (including positive and negative antecedent roles) gives candidate affected region under fixed dependency coverage. Changes can both disable and activate justifications; alternatives may preserve consequent, reachability not equivalent to exact changed set. Source culprit choice from contradiction support may remove one default, not necessarily all contradiction supports. Task: prove sound frontier/recomputation for explicit rule profile, handle SCCs/foundedness and protected premises, use all-support hitting-set MF-08-23. No claim one backtracking choice sufficient in general. PE-09 §3,7.

### MF-09-07 — ATMS raw derivability and admissible environments [D,P]
Finite assumptions A, premises P, finite ground positive rules R over N; D_R(E)=least positive closure seeded P∪E, monotone E⊆E'⇒D_R(E)⊆D_R(E'). Conflict designated bad derivable or independently admitted stable nogood. Consistent/admissible relative to encoded conflict profile, not all possible true contradictions or reality. Source pp.51–52; reconstruction PE-09 §6. Task: verify scoped rule soundness, conflict completeness separate; use MF-06-09. If bad derivable in empty environment all contexts rejected.

### MF-09-08 — Minimal nogood antichain and sound pruning [D,P]
G=min{E⊆A:bad∈D_R(E)}; inconsistent iff ∃g∈G,g⊆E (finite complete profile); upward closure follows monotone derivability; admissible sets downward closed. Removing supersets in G preserves same rejected family. Empty nogood means no admissible context. Task: prove, distinguish known nogood from globally minimal/complete, source p.55 guarantee conditional on detection/search order. No unqualified pruning after profile change. PE-09 §§6–7.

### MF-09-09 — ATMS label invariants and uniqueness [D,P]
L(n)=min{E admissible:n∈D_R(E)}. Source p.51 requires consistent, sound, complete (all admissible derivations contain a label support), minimal. For admissible E, n∈D_R(E) iff ∃e∈L(n),e⊆E by finite descent + monotonicity. Any family satisfying four properties equals L(n): each minimal support must be present, any extra larger violates minimality. Our proof sketch in PE-09 §6. Task: verify under fixed finite universe and exact rules; completeness relative to represented derivability, not all truth; partial discovery may not establish globally minimal/complete. Empty label ∅ vs {∅} unconditional support, subject to admissibility.

### MF-09-10 — Antichain AND/OR algebra [D,P]
Up(F)={E:some f∈F,f⊆E}; Up(min F)=Up(F) finite. OR=min(F∪G), AND=min{f∪g:f∈F,g∈G}. Up(OR)=union, Up(AND)=intersection; min representation unique; associative, commutative, idempotent, distributive, absorption inherited. ∅ OR identity/AND annihilator, {∅} AND identity. Multi-premise support product requires one environment from each antecedent, union all; zero premises unconditional. Task: prove each identity, qualify filter/admissible universe and support occurrence/proof distinction. PE-09 §6. No probabilistic independence from product. MF-01-12, MF-08-23.

### MF-09-11 — Least fixed point of raw support propagation [P,C,F]
Seed assumption singletons, premises empty environment; synchronously OR each rule's AND body into head then minimize. Up labels monotonically increase even when antichain size decreases. Finite N,A ⇒ at most |N|·2^|A| strict global growth rounds (plus check); environment-membership equivalence to synchronous positive closure by MF-09-10 and induction, unique least raw support fixed point. Filter labels by sound G afterward; early pruning requires fixed stable monotone scope. Task: prove termination, soundness/completeness relative to R, fair agenda equivalence, not complexity bound on wall time or all logic. PE-09 §6,9B. MF-06-09.

### MF-09-12 — Label size and antichain bound [P,S,F]
n assumptions ⇒2^n environments. All floor(n/2)-subsets form antichain of size binomial(n,floor(n/2)); realizable with explicit rule per subset. Sperner upper bound standard theorem, independent proof/literature pending. n=4 exhaustively enumerate 2^16 families: 168 antichains, maximum 6. Task: verify enumeration and prove exact bound, no complexity lower bound in succinct encoding or universal memory guarantee; labels need not compact every theory. PE-09 §6,9C.

### MF-09-13 — Out-assumptions and completion [D,X,C]
Source p.51: x and Out(x) mutually exclusive, exactly one in completed context; p.52 partial ordinary empty environment extend by Out(A) or Out(B), not both. Cannot assign every missing item Out automatically in partial lattice (both contradictory). Distinguish explicit complement/default tokens, incomplete evidence, authorized context completion. Default bad←a,OUT b yields bad for {a} but not {a,b}, counterexample to upward persistence. Task: define admissible completion and monotonic encoding or separate nonmonotonic semantics; no global CWA. PE-09 §5,7. MF-07-02/16, MF-08-02.

### MF-09-14 — Support survival, contraction and conflict repair [P,C]
Within fixed admissible E, n survives withdrawal D⊆E iff ∃e∈L(n) with e⊆E\D. Eliminate n iff D hits every support contained in E; to repair bad in raw E hit every raw minimal nogood contained in E. Minimal hitting sets correspond to maximal admissible subsets; empty nogood impossible to hit; protected removal constraints may block. Simultaneously preserve n by requiring at least one surviving support; hitting alone not optimality or preservation. Task: prove and verify compactness/coverage/authority, connect exact prior MF-08-23, not assume all known supports complete. PE-09 §7.

### MF-09-15 — Rule change vs context change and restoration [P,X,C]
R'⊆R fixed positive scope ⇒ raw D_R'(E)⊆D_R(E); admissible label may expand if conflict rule withdrawn. Adding rule can remove admissible contexts through new nogood. Minimal label not sufficient to reconstruct after deletion: a→q and a,b→q label {{a}}; remove first, {{a,b}} must restore. Two same-environment proof alternatives also collapse in labels. Task: independent proof of raw inclusion, retraction/reinstatement and version binding; preserve justifications, evidence and receipts or recompute; prove incremental result equals fresh oracle under exact update operations. PE-09 §7,9B. No incremental algorithm tested.

### MF-09-16 — Independent finite ATMS oracle and variant checks [F]
4 assumptions, 10 nodes, 7 rules: a,b→q;c→q;q,d→r;u→v;v→u;a,d→bad;empty→f. Variants full, delete c→q, delete conflict rule, add b,c→bad. 16 environments each; admissible counts 12,12,16,9, 490 environment-node comparisons, zero mismatch of raw antichain iteration+filter against independent per-context closure. Raw bad label matches enumerated G; filter uses oracle G. L(q),L(r) and nogoods in PE-09 §9B; u,v empty, f {∅}. 3 synchronous rounds each including equality check. Task: replay independently, verify label invariants and explicit changes, add actual incremental equivalence controls later; no production test. MF-09-07–11,15.

### MF-09-17 — LTMS signed support and context-compatible contradiction [D,P,C]
Source p.52 two labels l_t,l_f; four support statuses; current-context or assumption-based. Raw L+(p),L−(p), simultaneous support minimal family min{e+∪e−}. Positive and negative in distinct incompatible contexts not joint contradiction. Under fixed monotone signed rules derive conflict when common admissible pre-conflict environment contains both supports; newly discovered contradiction removes it from admissible set. Task: prove via MF-09-10 and scope exact negation/exhaustiveness, compare PE-07 four-valued semantics, no automatic Belnap/Dunn or explosion. PE-09 §8.

### MF-09-18 — Ground clauses and directional justification [D,P,X,S]
Classical clause ℓ1∨...∨ℓk plus complements of all other literals entails ℓi; all complements yield inconsistency. ¬p∨¬q∨r licenses three such directions, directed rule need not imply backward inference. Unit propagation incomplete: (p∨q)∧(p∨¬q) entails p without units, four sign variants unsat without units. Source p.55 double-negation sign visually confirmed; one positive definite Horn vs general Horn at most one positive incl constraints. Task: prove clause inference sound under classical jointly admitted premises, exact scope and original LTMS algorithm, compare expressive power; don't infer all classical consequences by unit propagation. PE-09 §8. MF-03-07, MF-04-01/04.

### MF-09-19 — LTMS source directional gap PE09-D1 [X,P]
Source pp.52–53 uses "won't read unless" Rain∧Day and "won't sleep unless" Night, necessary conditions Read→Rain∧Day, Sleep→Night, then derives actions from conditions. Countervaluations condition true/action false satisfy stated clauses, refute converse. Forward recommendation needs sufficient rule or justified biconditional; actual clauses not all printed, not proved implementation defect. Also excluded middle alone doesn't establish alternative from lack of support. Task: independently verify source wording and normalized proofs, preserve exact difference between necessary/sufficient constraints, no silent correction. PE-09 §8. MF-01-01/05, MF-04-02.

### MF-09-20 — Finite state planning, safe path and repeat pruning [D,P,F]
Source pp.53–55 farmer puzzle normalized four Boolean shore bits, safety and legal transitions in PE-09 §9D. 16 states,10 safe, DFS all safe simple paths, two solutions length 7 (source alone crossing only from shore2; unrestricted checked too). Repeated state cycle removable for reachability if state contains all relevant history, and nonnegative cost for no-worse path. Simple paths ≤|V|−1; not all paths/optimality guarantee under history or negative costs. Task: independent replay and prove exact abstraction and pruning soundness, distinguish state occurrence/history and cost. MF-07-20.

### MF-09-21 — Explicit child context and transition isolation [D,C]
Source toolkits ART/KEE/BEST explicit contexts, inherit parent data and change selected values, context-sensitive assumptions denote transitions. Candidate context record parent/version, state, transition license, premises, effects, provenance. Task: define safe update/branch isolation, prove sibling independence, replay and state sufficiency; no equivalence from matching final state alone. Historical toolkit capability claims not universal impossibility for other formalisms. PE-09 §10. MF-08-24.

### MF-09-22 — Scope of pruning, comparison and uncertainty [C,S,P]
Source pp.46–56 historical claims about search efficiency, one vs many solutions, all paths and minimal inconsistent environments, Table 1 features, benchmark 6.75/1.26≈5.36 old BEST experiment. Finite CSP always enumerable with decidable constraints; known conflict pruning only if persistent and known; label completeness not solver search completeness. Task: prove coverage/termination/resource boundaries, separate time, uncertainty, probabilities/fuzzy membership and qualitative support. No benchmark replay or general performance superiority. PE-09 §§1,9,11.

### MF-09-23 — Graph-native support and maintenance correspondence [C]
Candidate use neutral graph carrier with reified AND/OR justification incidence, typed premise and outlist roles, context-specific labels, nogoods, protected evidence/source archive, rule versions and receipts. Need prove encoding/decoding, actual scoped derivation and independent checker, alternative support retention, sound affected frontier, revision/reinstatement equal fresh recomputation, no unsupported cycles or self-certification. Do not adopt general TMS profile or second authority ledger from tutorial. PE-09 §12; MF-01-12, MF-03-09, MF-04-06, MF-08-23/24. No implementation or efficiency theorem.

### PE-09 proof queue and evidence ledger

Extend group B/G (MF-09-01,06,15,21,23), C/F (MF-09-03–05,07–17,19), D/E (MF-09-18/19), A/F/G (MF-09-02,12,20,22); overlaps intentionally retained. Original Doyle/de Kleer and other cited works to be examined in Batch B or authorized literature review; standard finite closure, antichain algebra, Sperner, hitting sets and clause inference proof obligations retained, not newly claimed novel results. Source defect PE09-D1 conditional on standard readings; no assertion publisher's code incorrect. Executed 3×8192 local JTMS states +10 toy states; 4×16 positive closure contexts with 490 admissible membership comparisons; 65,536 candidate antichain families; farmer 16 states and all simple solution paths. No incremental update, full JTMS, general LTMS or production solver validation. Exact hash recalculated; limited bibliographic lookup verified DOI. Prior 103 entries remain pending and unchanged.

**Historical stop (revision 4):** PE-01..09 extracted; next PE-10. All 126 grouped MF entries pending final qualification. Extend same register after every subsequent PE; no actual literature review or mathematical qualification campaign started.

## 12. PE-10 — Qualitative belief, probability and epistemic accuracy

Source: [PE-10](PE-10-U25-formal-epistemology.md), U25 Easwaran (2015), J Philos Logic 44:651–662, DOI 10.1007/s10992-015-9350-1. All PENDING. Distinguish selective source review, source-reported results, our finite definitions/proofs/counterexamples and engineering hypotheses. Exact original cited proofs not examined.

### MF-10-01 — Doxastic attitudes and representation boundaries [D,C]
Qualitative belief/disbelief/suspension vs quantitative credence; holder/context/version. Neither identical to truth, signed support, actual computation or admission; unconsidered distinct from suspension. Source §1–2.1. Four relations belief→credence reduction, reverse, non-reduction, common third notion. Task: formalize typing and justified-use policy vs constitution; no mapping unknown to .5, no empirical LLM internal-state claim. PE-10 §1,3; MF-02-04/11, MF-07-01/17, MF-09-17.

### MF-10-02 — Finite probability model and chance/credence [D,P]
Finite nonempty Ω, all subsets, p_i≥0, sum p_i=1, C(E)=sum masses. Normalization, additivity disjoint, complement and monotonicity. Probability-one not logical validity if zero-mass possibilities; finite full support ensures equivalence only within modeled event universe. Subjective uncertainty about deterministic fact not objective chance. Task: prove, distinguish modeled possibilities and actual coverage; no confidence from graph count. Source §§1.2,3, reconstruction PE-10 §2,7.

### MF-10-03 — Preference representation and Dutch-book assumptions [S,P,C]
Source Ramsey/Savage/Jeffrey utility/credence representation, Jeffrey nonuniqueness ratio of largest/smallest positive utility differences (exact hypotheses pending). For disjoint E,F identical payoff 1_E+1_F=1_{E∪F}; unequal linear prices permit sure gain/loss by long/short equivalent payoff, conditional on symmetric tradability, no friction, declared utility/settlement. Task: retrieve exact representation/Dutch-book theorems, finite vs countable additivity, preference and calibration limitations. No general theorem extracting credence from LLM output. PE-10 §2.

### MF-10-04 — Finite accuracy projection theorem [P,S]
Source Joyce reports probabilistic accuracy dominance under formal assumptions. Our restricted proof: truth vectors v(ω) of finite agenda, coherent marginals K=conv(v(ω)); x outside K, Euclidean projection q, (x−q)·(v−q)≤0. Difference squared losses ||x−v||²−||q−v||²≥||x−q||²>0 every modeled world. Task: prove projection inequality/existence/uniqueness, exact Brier scope, compare original Joyce conditions; not theorem for arbitrary scores, truth or actual calibration. PE-10 §2.

### MF-10-05 — Normative use and non-reduction [S,C]
Source Ross/Schroeder defeasible treatment as true, balancing expected reasoning complexity/value of action. Candidate separate attitude, credence, inference license, cost, acceptance; objective only after units and authority declared. Task: retrieve source formal conditions, no assumption scalar tradeoff uniquely justified or probability directly constitutes belief. PE-10 §3. MF-08-24, MF-09-23.

### MF-10-06 — Strict Lockean acceptance and lottery bound [D,P,X,F]
B_t={E:C(E)>t}, 0≤t<1. Upward closed by monotonicity, not conjunction closed. Uniform n-ticket one winner L_i complement singleton, C(L_i)=1−1/n, intersection empty; all accepted iff n>1/(1−t). Minimum n=floor(1/(1−t))+1. t=1 accepts none; equality not accepted. n=3 pairwise compatible, triple inconsistent. Exact finite check thresholds 1/2,3/4,9/10,19/20,99/100 minima 3,5,11,21,101. Task: prove and verify boundary, no universal claim every threshold set inconsistent. Source §2.2; PE-10 §4,10.

### MF-10-07 — Joint confidence and union bound [P]
C(∩E_i)≥max(0,1−Σ[1−C(E_i)]). No product without justified independence. Even high individual credence does not entail high joint confidence; may not establish consistency. Task: prove via complement and finite subadditivity, qualify strict inequality, independent evidence vs independent events. PE-10 §4; MF-01-05, MF-09-10.

### MF-10-08 — Symmetry impossibility and source theorem scope [P,S]
Uniform finite Ω, any nonempty proper accepted E, invariance under all state permutations entails acceptance of all its images; intersection empty; conjunction closure gives contradiction. Thus consistent invariant conjunction-closed family at most {Ω}. Our elementary proof not full Douven/Williamson theorem. Source reports finite equal/nearly equal partition, t<1, purely formal D, closure ⇒ triviality or contradiction; Smith infinite extension with coarse-graining preservation; Chandler lottery no nontrivial beliefs. Task: retrieve exact quantification, formal-property and partition conditions, below-threshold D limits, no universal impossibility claim. PE-10 §4.

### MF-10-09 — Language cardinality and model scope [X,P,C]
PE10-Q1: infinitely many meaningful/formula strings alone do not ensure uncountably many consistent complete descriptions (one Boolean atom, infinitely many formulas, two valuations). Countably many independent atoms with all assignments gives uncountable valuation set by diagonal argument. Task: distinguish language, model class, support cardinality, finite representation vs world completeness; qualify source p.656–657 assumption, don't infer infinite credal support from syntactic infinitude. PE-10 §4.

### MF-10-10 — Conditionalization and zero-probability scope [D,P]
C(F|E)=C(F∩E)/C(E) if C(E)>0; sequential conditioning E then F with positive joint mass equals conditioning on E∩F by cancellation. Zero mass undefined for ordinary formula, not automatic proof logically impossible. Task: prove, specify dynamics, model evidence/actual world changes separate, no arbitrary revision commutativity. PE-10 §5–6; MF-08-10/13.

### MF-10-11 — Finite probability core characterization [D,P]
Source r-core: C(E|F)>r for every conditioning event consistent with E, including Ω. Finite positive full-support, nonempty E, all events, 0<r<1. a=min mass included, b=outside mass; worst conditional a/(a+b) attained by singleton minimal state plus outside. Core iff (1−r)a>rb. Task: prove and qualify consistent vs positive-probability conditioning, zero masses, measurable/infinite spaces. PE-10 §5.

### MF-10-12 — Nested cores, prefix construction and closure [S,P,X,F]
Under 1/2≤r<1 and finite positive full-support, included min a>outside sum b≥each excluded mass; cores sorted prefixes, qualify kth by (1−r)p_k>r tail. Nested, smallest K exists; beliefs all supersets K, conjunction/consequence closed and consistent; uniform only Ω. PE10-Q2 r=.4 on two uniform states both singleton cores, conjunction fails, prefix misses alternate singleton. Scope omitted in p.658 passage, possibly implicit high threshold. Executed 495 finite cases, 7920 membership comparisons zero mismatches; no closure failure in tested range. Task: prove exact theorem and retrieve original core definitions; avoid unrestricted low-threshold/zero-mass extension. PE-10 §5,10.

### MF-10-13 — Abstraction and core operation dependence [P,X,F,C]
Coarse weights (.8,.2), r=.7, first event core; refine .8 into two .4, event probability still .8 but worst conditional 2/3, not core, smallest refined core Ω. Verified exact masks. Coarse→refined example, not counterexample to Smith's fine→coarse condition. Task: characterize event algebra/partition mappings preserving probabilities, cores and acceptance, scope of conditioning language; verify original coarse-graining theorem separately. PE-10 §5; MF-08-09, MF-07-20.

### MF-10-14 — Tracking Bayesian updates and revision postulates [S,C]
Source Lin/Kelly acceptance β, revision *, desired β(C(.|E))=β(C)*E; persistence for evidence entailed by old full belief set (weaker than AGM compatible-evidence preservation), if believed after E and ¬E then already believed, defined updates required. Source reports pairwise mass ratio rule, richer discrete data than B, failure of relevant AGM axioms, no exact algorithm printed. Task: retrieve original definitions, all theorem conditions and proof, compare 1982 PE-08 not conflate. PE-10 §6.

### MF-10-15 — Belief-only update counterexample and quotient theorem [P,X,F,C]
C1=(.8,.15,.05), C2=(.8,.05,.15), r=.7 same minimal core {a}; E={b,c} yields cores {b} vs {c} after conditioning, computed exactly. No deterministic update of qualitative current B alone tracks both. General β:X→Y, U_e:D_e→X, induced update on β(D_e) iff β(x)=β(x')⇒β(U_e x)=β(U_e x') for x,x'∈D_e. Necessary by function, sufficient well-defined representative choice; definedness independent of representative iff D_e union of fibers. Task: formal proof, simultaneous update families, sufficient retained state, relation PE-08 equivalent bases and PE-09 dominated support. PE-10 §6. MF-08-09/24, MF-09-15.

### MF-10-16 — Action-relative belief and utility ratios [S,P,X]
Source Weatherson special all-live-act finite utility/state model: r=max utility gap/min positive gap, accepts supersets of r/(r+1)-core; exact original theorem, conditional preference and Jeffrey link pending. Our reversal when 0<C(P)<1: payoff indicator P vs constant k with C(P)<k<1, preferences reverse after conditioning P. Live options restriction necessary for unrestricted no-reversal property. Task: verify exact decision assumptions, ties and utility ratio; don't identify pragmatic utility with epistemic score or authorization. PE-10 §6.

### MF-10-17 — Epistemic accuracy score and dominance [D,P,C]
Fixed finite agenda, B accepted, R,W>0, S_B(ω)=R·#true−W·#false; suspension contributes zero. Strong domination strict every state vs weak ≥all/>some; coherent=not strongly dominated (source natural reading). Not logical consistency, actual truth or evidence. Agenda/multiplicity matters, infinitely many terms may diverge; require explicit weights/summability if extending. Task: formalize source scoring and exact dominance, holder/context, signed attitudes; proof not objective valuation policy. PE-10 §7,9.

### MF-10-18 — False-fraction bound and expected threshold [P,S]
m_B>0, S_B=Rm_B−(R+W)f_ω. If f_ω/m_B>R/(R+W) all states, all-suspend strictly dominates; equality not strict; necessary not sufficient for coherence. E[S_B]=Σ[(R+W)C(P)−W], no independence required, finite independent binary choices maximize by above τ=W/(R+W), below don't accept, equality tie. Cross-attitude constraints alter optimization. Task: prove and distinguish threshold vs error bound, verify weighted extension only with justified nonnegative weights. Source p.660; PE-10 §7.

### MF-10-19 — Tripartite score extension and boundary [P,C]
Our extension exclusive choices accept P, accept ¬P, suspend. Scores expected (R+W)p−W,(R+W)(1−p)−W,0. τ≥.5: accept p>τ, reject p<1−τ, suspend interior, ties at boundaries; τ=.5 ties all at .5. τ<.5 choose larger acceptance score (p above/below .5), both tie at .5, suspension not strictly optimal. Do not independently accept incompatible attitudes; no claim source defines all these cases. Task: prove, distinguish normative choice from actual belief/support and unconsidered. PE-10 §7.

### MF-10-20 — Expected optimality and coherence vs consistency [P,X,F]
If expected score maximal under some normalized C, no strictly better all-state score; weak dominance needs positive mass on improvement state (full support suffices). Three-ticket uniform, R=W=1, τ=.5, accept all loss events, inconsistent but score [1,1,1], expected optimal within fixed three-proposition agenda. All 8 profiles enumerated, only empty strongly dominated; consistent incomplete set may be dominated by adding guaranteed truth (if in agenda). Task: proof and exact dominance/agenda scope, no converse or endorsement of inconsistent factual admission. PE-10 §8,10.

### MF-10-21 — Strict vs weak threshold representation and ties [P,X,F]
PE10-Q3 p.660–661: strict above for beliefs and strict below for nonbelief excludes suspension of P and ¬P at τ=.5, though fair C yields equal expected0 for every binary profile (verified 4 profiles, 2 worlds). Strict nonrepresentation does not imply strictly better expected belief set. If Lockean iff > with ≤ for nonbelief, both suspension represented; distinguish exact source wording and intended later theorem. Weak conditions accepted ≥τ, unaccepted ≤τ iff independent binary expected optimum; violation implies strictly beneficial flip, ties may only give equal score. Task: prove and independently verify original later representation claims; no blanket refutation. PE-10 §8,10.

### MF-10-22 — Finite credence feasibility and nonuniqueness [D,P,C]
Event incidence M, p≥0, sum p=1. Weak threshold linear constraints on Mp; strict existence iff feasible positive margin δ in signed gaps s_i[(Mp)_i−τ]≥δ (nonempty finite agenda), min finite strict gaps>0. Boundary-only weak set may have no strict feasible p. Example one accepted event τ=.7 allows all probabilities in (.7,1]. LP bounds over feasible model set, not uniquely justified numeric value or calibration. Task: proof, strict/open domain endpoints, infeasibility vs timeout, original representation theorem; no LP run. PE-10 §8.

### MF-10-23 — Supports, probabilities and score multiplicity [P,X,C]
If Q iff [(a∧b)∨c], C(Q)=C(a∧b)+C(c)−C(a∧b∧c); sufficiency alone gives lower bound, equality requires exhaustiveness; independence if established gives scalar product formula. Alternative labels/proof count not probability, shared roots matter. Score duplicate P example P true,Q false, R=W=1, score0 vs +1 if P counted again, same extensional content. Task: prove inclusion–exclusion, event interpretation and adequacy, preserve proof/source identities separately from scoring agenda; no risk from topology. PE-10 §9; MF-09-10/15, MF-02-05.

### MF-10-24 — Finite experiments and graph epistemic interface [F,C]
165 positive 4-state weights sum12 ×3 thresholds=495 cases, 7920 core membership bits, 719 core occurrences, zero direct vs sorted mismatch and no conjunction-closure failure; low-r, refinement, conditionalization witnesses, lottery minima and 8/4 accuracy profiles as PE-10 §10. Task: independently reproduce, qualify finite scope and prove generalized results; typed graph/probability/attitude policy interface, provenance/model/authority and actual computation distinct. No production test, calibration, implementation, objective or threshold adopted. MF-07-21, MF-08-24, MF-09-23.

### PE-10 proof queue and evidence ledger

Extend groups A/C/E/F/G as relevant: MF-10-01–05 representation/accuracy and inference, 06–09 threshold/symmetry/model scope, 10–16 conditioning/cores/revision/pragmatics, 17–22 scoring/representation/feasibility, 23–24 graph correspondence and finite checks. Exact primary proofs cited in PE-10 §11 pending; no S01–S12 restart. PE10-Q1 infinite-sentence assumption, Q2 core threshold range, Q3 strict vs weak ties recorded as qualifications, not proven defects in underlying original works. Source pp.658,660–661 visually verified, SHA-256 matches R4, DOI verified. Finite checks use exact integers, not general proof, no LP or production execution. Previous 126 entries unchanged and pending.

**Historical stop (revision 5):** PE-01..10 extracted; next PE-11. All 150 grouped MF entries pending final qualification. Extend same register after every subsequent PE; no actual literature review or mathematical qualification campaign started.

## 13. PE-11 — Formal representations of belief, dynamics and bridge principles

Source [PE-11](PE-11-U23-formal-representations-of-belief.md), U23 Genin and Huber, SEP substantive revision 2020. All PENDING. Exact uploaded DOCX, selected raw paragraphs and formula tables checked; normalized mathematics marked as ours. Source citations are reports, original papers not independently reviewed.

### MF-11-01 — Event algebras, semantic valuation and context [D,P]
§1.2 W scoped possibilities, events subsets, Cn by intersection and entailment, valuation homomorphism, syntax vs extensional equivalence. Fields/sigma-fields generated by intersection; finite k-cell partition 2^k unions, countable partition finite/cofinite algebra vs sigma-field all cell unions. Task prove closure and representation, differentiate fixed-model inclusion/validity, centered contexts and finite coverage. PE-11 §1; MF-01-02, MF-02-05, MF-10-09.

### MF-11-02 — Consequence closure and countable premises [P,S]
Reflexivity, monotonicity, Cut imply transitivity; deduction theorem and soundness separate from completeness/execution. Countably infinite Δ finite prefix Cn union independent of enumeration by monotonicity and finite subset capture; compactness needed for semantic correspondence beyond finitary definition. Task verify exact calculus, empty premises, countable/uncountable cases, no inference from bounded search failure. PE-11 §1; MF-04, MF-08-01/02.

### MF-11-03 — Defeasible consequence and reason defeat [D,C,X]
α~β defeasible inference from total evidence, may fail truth preservation; rebutter reason for ¬β, source p.9 describes undercutting as ¬α, distinguish premise defeat from attack on justification link with premise true. Thermometer, composers, Ford illustrate compatible evidence withdrawal. Task inspect original Pollock and formalize typed reason-link defeaters, preserve positive inference vs default/negative failure, no arbitrary graph-edge causality. PE-11 §2; MF-09-03/06/15.

### MF-11-04 — KLM System P/R and conditionalization [S,P]
Normalized LLE α≡β,α~γ⇒β~γ (Q1 supplied KLM2 table instead right-equivalence formula); reflexivity,RW,Cut,CM,Or; test AND separately. Cut+CM gives C(α)=C(α∧β) for α~β. Conditionalization α∧β~γ⇒α~(β→γ) by RW, reflexivity, Or, LLE. RM α~β and not(α~¬γ)⇒α∧γ~β; with conditionalization/closure, expansion on compatible evidence. Task verify exact original axioms, AND derivation, normative limits, nonentailment vs failure. PE-11 §2.

### MF-11-05 — Finite preferential semantics and infinite smoothness [D,P,X,F]
E~H iff M(E)⊆H for strict partial order minima. Finite M(E)⊆F⇒M(E∩F)=M(E) by descent; Or minima subset union, P laws. Infinite counterexample x incomparable with descending N chain; M(W)={x}, restrict {x,0}, new 0 minimal, CM fails. Q2 smoothness/definability/consistency assumptions, minimal vs least distinction; source simplified representation not general. Task prove exact conditions and compare original KLM. 19 finite orders zero P mismatches. PE-11 §2,11A.

### MF-11-06 — Ranked order, rational monotonicity and ties [P,X,F]
Ranked levels allow ties; M(E)∩F≠∅⇒M(E∩F)=M(E)∩F, RM. Finite full events RM⇒modularity x≺y⇒x≺z or z≺y via triple witness; modularity gives transitive incomparability and ordered classes. 19 partial orders,13 RM and modular,6 failures, zero equivalence mismatch. Strict total order on distinct worlds would force single minima, not general tied beliefs. Task prove and distinguish partial order, total preorder, smoothness and finite/infinite setting. PE-11 §2,11A.

### MF-11-07 — AGM postulates in core representation [S,P,C]
Eight AGM revision laws as PE-11 §3. B_K={H:K⊆H}, reverse inclusion; K_E⊆E, inclusion K∩E⊆K_E, preservation compatible ⇒K_E⊆K∩E; conjunctive analog. Empty evidence inconsistent convention. Conditionalization↔Inclusion by deduction theorem/MP. Source R↔AGM needs consistency preservation relative to full event/model scope; universal relation or excluded possibilities counterexamples to bare converse. Task exact original theorem, no conflation with 1982 choice contraction. MF-08-05/12/18.

### MF-11-08 — Entrenchment order and finite rank representation [D,P,S]
Dominance/conjunctivity/transitivity imply comparability and e(A∩B)=min(e(A),e(B)) in numeric realization. Minimality unaccepted bottom, maximality top tautologies. e(H)=ρ(¬H) finite full rank realization; revision retain e(H)>ρ(E), add E, close gives E-minimal worlds (all survivors contain all worlds rank≤ρ(E)). Proof PE-11 §3. Task exact Gärdenfors/Makinson theorem, infinite rank boundary, ordinal vs numeric/credence and iteration underdetermination. MF-08-15/20, MF-10-15.

### MF-11-09 — Modal higher-order belief and accessibility [D,P,S]
§2.3 holder-indexed B,K and nested claims; transitivity→positive introspection, reflexivity→factivity, seriality prevents vacuity. If R_B⊆R_K, Kφ⇒Bφ. Task tie to MF-07 proofs and explicitly distinguish access vs ordinary graph dependency, static vs dynamic epistemic logic, no omniscience assumption on bounded agent. PE-11 §3.

### MF-11-10 — Additivity, regularity and conditioning domains [P,X]
Finite/cofinite field on N with finite0/cofinite1 finitely additive not countably additive; equal singleton mass impossible countably additive uniform countably infinite; continuity from below approximate tail<ε, not arbitrary exact equality. Regularity positive every nonempty event, impossible on uncountable measurable singletons; ratio conditioning requires positive mass, primitive conditional measures different. Task prove, specify event algebra and update domain. PE-11 §4, MF-10-02/10.

### MF-11-11 — Finite squared-accuracy coherence equivalence [P,S]
Extend MF-10-04: q in convex hull of truth vectors, representing distribution with E[v]=q; any x≠q has E(loss_x−loss_q)=||x−q||²>0, hence cannot weakly dominate q. Incoherent x strictly dominated by projection. Finite squared-loss undominated iff coherent, not arbitrary score/infinite agendas. Task proof, original Joyce conditions, distinguish empirical calibration, Bronfman score choice. PE-11 §4.

### MF-11-12 — Jeffrey conditioning and noncommutation [D,P,X,F]
P'(H)=Σq_iP(H|A_i) on partition positive prior cells, q normalized; probability, prescribed marginals, within-cell conditionals fixed for positive new masses, uniqueness by total probability. Strict conditioning special case. Crossing partition updates exact example p=(.4,.1,.1,.4), first bit target .8, second .7: AB and BA different rational vectors PE-11 §4,11E. Task verify proof and domain, update order/identity, source self-location/undermining challenges. No arbitrary commuting revision.

### MF-11-13 — Material conditional bound and fixed-threshold inclusion [P]
P(E→H)−P(H|E)=(1−P(E))(1−P(H|E))≥0, P(E)>0. Fixed ≥s or >s posterior accepted H entails prior accepted material conditional, hence AGM Inclusion under declared closure. Does not imply preservation or ban ampliative inquiry. Task proof and distinguish from actual logical consequence/proof. PE-11 §4,8; MF-01-01, MF-10-06.

### MF-11-14 — Ignorance, partitions, entropy and action scope [P,C,S]
Indifference not invariant under arbitrary partition refinement (3 colors vs binary); finite entropy max log n uniform, countably infinite unconstrained finite entropy unbounded via finite uniform n. Task proof/existence assumptions, chance vs ignorance, act-state logical vs statistical vs causal independence and EU prerequisites. Fair .5 vs unknown bias not uniquely determined by evidence. PE-11 §4; MF-10-03/16.

### MF-11-15 — Credal sets and convexification [D,P,X]
Nonempty C, lower inf/upper sup probabilities dual by complement; compactness for extrema; memberwise conditioning only defined members with explicit policy. Convex hull preserves linear bounds but mixture independent p=.2,q=.8 gives joint .34 vs .25; mixture biased hypotheses can include excluded fair. Task prove, exact convexity normative assumption, risk vs ambiguity, no independence from graph paths. PE-11 §5.

### MF-11-16 — Event envelopes lose update information [P,X,C]
C1=conv{(.5,.5,0),(0,0,1)}, C2={p simplex,p_a,p_b≤.5}. Same intervals on all 8 events by coordinate/complement bounds, C1 p_a=p_b, C2 not. Condition on {a,b}: C1 posterior a=.5, C2 [0,1]. Task verify exact compact convex sets, inf/sup, maximal compatible set vs original, operation-preserving quotient MF-10-15. No LP run. PE-11 §5.

### MF-11-17 — Dempster–Shafer mass and envelope [D,P]
Finite normalized m(∅)=0,Σm=1,m≥0; Bel(E)=Σ_{S⊆E}m(S), Pl=1−Bel(E^c)=Σ_{S∩E≠∅}m(S), gap mass intersecting both. Allocation of focal masses within S gives compact convex probability family attaining Bel/Pl extrema, proof each mass choose inside/outside when possible. Task prove complete monotonicity, Möbius inversion, distinguish credal/pignistic and original DS updates; not all credal sets DS. PE-11 §5.

### MF-11-18 — Superadditivity insufficiency for DS [X,P,F]
Q3 source only superadditivity insufficient. Three-world B(singleton)=0,pair=.6,whole1,empty0. All disjoint superadditive tests pass, but Bel(ab)+Bel(bc)>Bel(W)+Bel(b), m(W)=−.8. Task verify finite Möbius inversion and standard DS assumptions, distinguish supplied summary from original theory. Q4 gross vs net wager arithmetic and source marble typo recorded PE-11 §§5,8, not independent mathematical axiom. No claim general lower probability DS.

### MF-11-19 — Possibility, necessity and plausibility [D,P,C]
π max1, Π(E)=max π, empty0, Π union=max; N=1−Π complement, N intersection=min; N≤Π. Normalized maxitive two-state both .5 impossible; both possible1 necessity0 not fair probability. Plausibility normalized monotone general framework, fuzzy membership degree truth vs epistemic uncertainty. Task proof, scope, conditional update variants, no arbitrary cross-scale conversion. PE-11 §6.

### MF-11-20 — Ranking calculus, full beliefs and entrenchment [D,P,S]
κ normalized min0, ρ(E)=min rank, empty∞; union min, antitone. β(E)=ρ(E^c)−ρ(E), full belief β>0 iff contains zero-rank worlds; β>t iff contains all κ≤t for t≥0. Cogency given event domain; finite vs countable/complete minitivity distinction. Q5a min not ordinary arithmetic superadditive. Task prove, original Huber/Spohn consistency argument requires independent mp-reliable hypothetical sources, not source counts. PE-11 §7; MF-11-08.

### MF-11-21 — Ranking update inequality and RM boundary [P,X,F]
ρ(H|E)=ρ(H∩E)−ρ(E) when finite rank E, restrict/renormalize; conditional β=ρ(E∩¬H)−ρ(E∩H)≤β(E→H), since material consequent rank ≤ρ(E∩H). Q5b printed reverse; κ=(0,2,3),E={b,c},H={b}, material3,posterior1. 342 finite comparisons zero corrected mismatch,84 strict reverse counterexamples. RM at threshold0 when E compatible with zero core; t=1 κ=(0,1,2), E={b,c},H={a,b}, old2 posterior1, E not disbelieved at t, failure. Task qualify ∞ conventions, iterative domains, original proof. PE-11 §7,11D.

### MF-11-22 — Extremal probability and infinite cogency [P,X,S]
Finite P=1 events all supersets of positive support K, conditioning positive E K∩E, no former certainty lost; corrigibility limited. Q6 atomless [0,1] all complements of singleton probability1, intersection all empty; arbitrary-intersection cogency fails, countable closure requires countable additivity. Source cogency and AGM scope positive evidence only, empty evidence convention. Task prove and distinguish probability-one vs truth; weak threshold s=1 boundary. PE-11 §8, MF-10-02.

### MF-11-23 — Strong/weak Lockean thresholds and undercutting [D,P,X]
Source ≥s, unlike PE-10 >t; lottery min ceil(1/(1−s)), fixed vs per-state threshold. Korb construction independent A with s<P(A)<1 and lottery losses, ¬A∨L_i plus A collectively self-undermining; exact source proposal scope pending. Ford weights .6,.3,.1, H first two, E last two, .9→.75, compatible loss at s∈(.75,.9]. Q7 bus wording apparently reverses evidential example, no attribution without original. Task proof, evidence type/provenance and consistency, compare PE-10. PE-11 §8.

### MF-11-24 — Golden-ratio restricted preservation [P,S,F]
Source Shear/Fitelson basic AGM on cogent prior/posterior, s∈(.5,φ^-1]. Our finite proof: p(k)>1−s for k∈K, |K|≤2; inclusion by same mass; singleton persists, two-cell outside mass<2s−1. If x outside K in posterior K_E and k∈K∩E, p(x)>(1−s)^2/s≥2s−1 from posterior threshold, contradiction. Hence compatible preservation. 84 cogent-prior cases,1200 prior/posterior pairs, zero success/inclusion/preservation mismatch; other laws by construction. Task independent proof original scope, exact equality boundary, no supplementary laws claimed. PE-11 §8,11C.

### MF-11-25 — Humean stability, weak threshold and fragility [P,X,S]
Finite positive W, cogent B_K, HT_r iff K r-core: supersets stable, missing k fails singleton evidence. WLT_{P(K)} iff min inside>outside mass, equivalent HT_.5 (allow s=1); r≥.5, multiple cores not uniquely selected. Geometric p(n)=2^-n all proper K fail: omitted j/included k>j condition pair≤1/3 or bounded K max k tail conditional1/2. ε perturbation p1+.ε,p3−ε enables {1,2} stable. Source AGM+high-probability⇒HT reported, converse reset E loses prior K; close B_E as supersets. Task original Leitgeb conditions, infinite event scope, quantitative fragility. PE-11 §9; MF-10-11–14.

### MF-11-26 — Odds-threshold tracking and retained order [D,P,X,F]
Finite partition positive p_i, fixed t>1, i≺j iff p_i>t p_j, strict partial order; minima p_i≥max p/t; conditioning on union of cells preserves ratios within E, restricting order gives same minima as posterior. Success/inclusion/CM, preservation fails p=.5,.2,.3,t2, E last two. 165 profiles×3 thresholds×15 events=7425 checks zero mismatch; no transitivity failure. Source sensible-rule impossibility reported, definition omitted; exact infinite proof pending. Task retained order vs current belief only, update domain, original Lin/Kelly and MF-10-15. PE-11 §9,11B.

### MF-11-27 — Epistemic content utility and maximum [P,X,F,S]
Levi P distinct m content measure, cont(H)=m(¬H), E(H)=P(H)−q m(H), q∈(0,1). Finite unions cells maximize by all positive contributions, no negative, zero optional; union all maxima includes zero, positive exists (sum1−q>0). Uniform m_i=1/n threshold p_i≥q/n for union ties. Q8 positivity not maximality as printed; .6,.3,.1 q=.6 scores [.0,.4,.1,.5,−.1,.3,0,.4], max mask3. Task verify original source objective and tie convention, distinguish from PE-10 per-belief reward, content/utility model not selected. PE-11 §10.

### MF-11-28 — Integrated typed belief model and verification obligations [C,F]
Retain semantic event scope, holder/version, evidence/reason link, probability/credal/rank/possibility/DS type, current belief and richer state, update operator/domain, selection utility, independent admission. Static equivalence not enough (MF-10-15, MF-11-16/26). Tests PE-11 §11: 19 finite orders,7425 tracking,1200 cogent pairs,342 rank cases, DS/Jeffrey/Levi witnesses. Task prove representation and operation preservation, reproduce all checks, source Q1–Q8 independently clarify during qualified review, no graph-native architecture or universal uncertainty score adopted. PE-11 §12.

### PE-11 proof queue and evidence ledger

Extend groups A/B/C/D/E/F/G as relevant; prioritize MF-11-04–08 (defeasible and ranked semantics), 10–14 (probability, updates and accuracy), 15–21 (non-probabilistic and imprecise models), 22–27 (bridge theorems), 01–03/09/28 (semantic correspondence and obligations). Original KLM/AGM/Pollock/Spohn/Huber/Leitgeb/Lin–Kelly/Shear–Fitelson/Levi/DS proofs not independently examined. All prior 150 identifiers preserved, not requalified. Eight grouped source qualifications explicitly preserved; no publication-level erratum claim. Finite results not universal proofs. Exact source hash checked against R4, bibliography confirmed via ScholarGPT, formula conversion limitations. No implementation/CI or actual literature review.

**Historical stop (revision 6):** PE-01..11 extracted; next PE-12. All 178 grouped MF entries pending final qualification. Extend same register after every subsequent PE; no actual literature review or mathematical qualification campaign started.

## 14. PE-12 — Historical formal representations, conditional ranks and update algebra

Source [PE-12](PE-12-U24-formal-representations-of-belief-historical.md), U24 Franz Huber 2009 archival PDF, first published 2008. Same source lineage as PE-11, not independent corroboration. All PENDING. LS2/4/5/8/9 applied; exact local hash and complete extraction, targeted visual and public archive checks. Original cited papers remain pending. New entries emphasize historical-specific mathematics/qualifications, not duplicate every PE-11 result.

### MF-12-01 — Relative confidence, threshold and centered objects [D,P,X]
Under probability complement law p(A)>p(A^c) iff p(A)>.5; DS counterexample Bel(A)=.3,Bel(A^c)=.2,m(W)=.5. Belief holder/time/object vs numeric relation. Center (w,a,t), same uncentered world different truth of indexical; projection forgets center and event may not be saturated on fibers. Time change same world not necessarily factual conditioning. Task prove scope and context transport, relate PE-02/07/MF-10-15. PE-12 §2.

### MF-12-02 — Complete generated fields and observational equivalence [D,P]
x~_A y iff same membership for every E in field A; class C_x=intersection of all E containing x, by complement closure. Complete γ(A) all unions of classes, proof generated complete field and containment both directions; γ(A)=P(W) iff separates points. Finite k classes 2^k events. Task independently prove infinite cases, distinction complete field vs measure completion and graph coverage. PE-12 §2; MF-11-01.

### MF-12-03 — Finitary syntax versus sigma/complete closure [P,X,S]
Countable atoms, W={0,1}^N, all-atoms-true not finite formula (flip unmentioned atom), singleton valuation countable intersection; σ(A) product Borel field cardinality continuum (standard proof obligation), complete γ(A)=P(W) cardinality 2^continuum. Fixed finitary language only, not universal insufficiency of all syntax. Task verify Borel-code cardinal bound, context/definability, closure scope. PE-12 §2.

### MF-12-04 — Strict/weak dominance and singleton-target reachability [P,C,S]
Historical accuracy strict improvement every world vs 2020 weak dominance, different relations e.g. losses(0,1) vs(0,2). Finite squared-loss MF-10-04/11-11 unchanged. Jeffrey singleton partition positive prior realizes arbitrary target q; proof conditional indicators, unique given target; no theorem unconstrained evidence or atomless uncountable reachability. Task exact original Joyce/Jeffrey assumptions, target authorization, regular probability1 trivial on field. PE-12 §3.

### MF-12-05 — Factual versus inferential evidence on credal models [D,P,X,C]
Source §2.5 Weatherson model filtering. T_E(C) images positive-mass members, F_G(C)=C∩G. p=(.4,.1,.5),q=(.6,.3,.1), E={a,b}, G current r(a)>.5; filter then condition retains q_E=(2/3,1/3,0), condition then filter includes p_E=(.8,.2,0). Distinct current-state vs prior-model evidence. If G invariant on defined inputs or predicate retained on tagged original p, appropriate commutation. Task proof, model version/provenance, empty domain, original Weatherson. PE-12 §3; MF-11-16.

### MF-12-06 — Historical threshold partition and closure qualifications [X,P]
Q1 p.18 disjoint partition all probabilities>1−ε impossible n≥2, ε≤.5 by sum1; ε=1 strict intersection<0 impossible. Correct nonpartition high-probability family and intersection≤t for t∈[0,1), uniform loss events n>1/(1−t), n≥2; strict vs nonstrict PE-11. Q2 extensional propositions not automatically closed under conjunction; same lottery. Task verify original source wording and normalized theorem; no universal belief threshold. PE-12 §3; MF-10-06/11-23.

### MF-12-07 — DS partition ignorance and refinement monotonicity [P,D]
For normalized finite masses m, partition Q, I(Q)=1−ΣBel(H_i)=sum masses on focal sets crossing ≥2 cells. If Q' refines Q on fixed W,m, I(Q')≥I(Q), crossing old implies crossing new. Binary gap Pl−Bel. Additive iff all mass on singletons finite full frame (sum singleton beliefs1). Task prove, arbitrary partition/focal mass extensions, distinction reframe vs same-frame refinement; historical mass formula clarifies MF-11-17/18. PE-12 §4.

### MF-12-08 — Truth-functionality versus marginal uncertainty [P,X]
Uniform four worlds p(A)=p(B)=.5 with joint 0,.25,.5 depending on relation, no universal function of marginal probabilities alone. Fuzzy min/max chosen truth operations, not epistemic probabilities; possibility union max not intersection determined. Q3 local source conjunctive wording/normalization max vs sup, semantics vs belief. Task exact model interpretation and dependence conditions. PE-12 §5.

### MF-12-09 — Countable necessity closure failure and uniform gap [P,X]
W={w0,w1,...}, π(w0)=1, π(w_n)=1−2^{-n}; A_n=W\{w_n}, N(A_n)=2^{-n}>0, intersection {w0} with N=0. Globally attained normalization, finite closure but not countable. Complete maxitivity implies N(intersection)=inf N, uniform lower bound δ>0 sufficient. Sup-only normalization may also fail consistency. Task qualify event domain, rank positive gap. PE-12 §5; MF-11-19/20.

### MF-12-10 — Minimitivity, pointwise representation and infinite closure [P,X]
On P(N), ρ(empty)=∞, finite nonempty=1, infinite=0 is normalized finitely minimitive, not countably (singletons rank1, union0), no pointwise reconstruction, full beliefs cofinite, countable intersection empty. Countably/completely minimitive integer ranks yield corresponding closure/consistency on sigma/complete field since positive ranks≥1. Completely minimitive on P(W) gives pointwise singleton-min representation. Task prove and compare Huber 2006 exact conditions. PE-12 §5.

### MF-12-11 — Min vs product possibility conditioning [D,P,X,F]
x=Π(A)>0,z=Π(A∩B)≤x; min(x,y)=z unique y=z when z<x, any y∈[x,1] when equal; extra convention needed. Product gives y=z/x. Log transform ρ=−log Π, inf over ranks, exact union min and product conditional subtraction, π=b^{-κ} integer special case, zero↔∞. 1064 exact rational base2 comparisons zero mismatch. Task qualify real inf/attainment, zero domain, original Spohn/Halpern, not equivalence to probability. PE-12 §§5,10E.

### MF-12-12 — Rank infinite-evidence conventions and success [X,C]
Q4 min not arithmetic superadditive; Q5 ∞−∞=0 source convention yields rank0 for all nonempty events under impossible/infinite-rank evidence, e.g. κ(a,b)=(0,∞), condition b yields both possible; not ordinary successful hard conditioning. Empty evidence reset distinct from inconsistent theory or undefined update. Restrict ordinary update finite rank E, explicitly authorize reset otherwise. Task exact source convention and alternative revision policy, no use of ∞ as generic unknown. PE-12 §6.

### MF-12-13 — Spohn conditionalization and uniqueness [D,P,F]
For finite κ and partition nonempty cells, c_i=min rank in cell, target n_i min0, κ'(w)=κ(w)−c_i+n_i; proof normalization, target minima, preserved within-cell differences for finite targets, uniqueness for specified inputs, hard update special case ∞ others. Singleton target reachability no vacuity. 65 four-state profiles×7 bipartitions×5 finite targets=2275 checks, zero mismatch. Task qualify infinite targets, prior infinite cells, original theorem; no target evidence authorization from formula alone. PE-12 §7,10A.

### MF-12-14 — Evidence orientation and update commutation [P,X,F,S]
Spohn crossing example κ=(0,2,2,0), first bit1 target0/other2, second bit1 target0/other1, results (1,4,1,0) vs (2,3,3,0). Fixed penalties U_d=norm(κ+d), U_e U_d=norm(κ+d+e)=U_d U_e; fixed positive likelihood T_l=normalize(p·l), T_m T_l=normalize(p·l·m), same space and fixed admissible factors. 1216 shift checks,384 likelihood checks zero mismatch; not inference independent evidence. Result-based d_i=n_i−c_i depends on current κ; Jeffrey q_i/P(A_i) similar. Task prove and compare original Field/Shenoy; qualify ∞/zero cases and order-dependent evidence. PE-12 §7.

### MF-12-15 — Historical AGM formula corrections and finite Harper link [P,X,F,S]
Q6 p.42 *5 tautological antecedent Cn({α})=Cn({α})⇒all revisions same, contradict success+consistency p vs¬p. p.43 entrenchment formula missing Cn; κ=(0,0,1), E={b,c}, survivors ab,W plus bc miss b. 133 finite cases,63 raw closure failures,0 corrected mismatch. 2020 closure/restated extensionality verified. Older contraction and revision numbering preserved incl *6 Harper-style B∩B*¬A; finite core K∪M(¬A), vacuity/success/recovery conditions as PE-12 §8. Task original AGM proof, exact postulate variants, regularity. PE-12 §8,10B; MF-08/11-08.

### MF-12-16 — Same full belief, different future rank revisions [P,X,C]
Source p.45 positive Spohn strength n on complement yields identical zero core M(E) for all n>0. κ=(0,1,2), E={b,c}, n1 vs3 gives (1,0,1),(3,0,1), both core{b}; condition F={a,c} gives {a,c} vs {c}. Therefore current belief abstraction fails update congruence MF-10-15; ∞ hard update excludes revival via ordinary finite-rank conditioning. Task prove generalized state sufficiency, independent iterated revision original papers, no rank architecture adopted. PE-12 §8.

### MF-12-17 — Labeled preferential states and quotient hazards [X,C,S]
Historical §3.5 correct LLE, explicitly smoothness; source order on ModL yet applied to states, define state order/pullback. Distinct states s1,s2 label a, t label b, s1≺t≺s2; existential quotient edges a≺b,b≺a cycle although original strict order valid. Not theorem no alternative semantics-preserving quotient. Task formalize label equivalence, definable evidence, smoothness and operation preservation; historical vs 2020 Q1/Q2 plus public KLM2 error and rank inequality confirmed, reuse MF-11-04/05/21. PE-12 §8–9.

### MF-12-18 — Edition-aware mathematical evidence and typed epistemic operations [C,F]
One source lineage, distinct version claims and correction provenance. LS2/4/5/8/9 evidence ledger PE-12 §§0,9–11. 2275 Spohn,133 revision,1216 fixed shifts,384 fixed likelihood,1064 log comparisons; exact bounded tests, proof qualifications pending. Typed evidence factual/model/center/rule, result vs evidence-oriented, context/algebra, support/credence/rank/possibility, acceptance separate. Candidate mathematical unification via operation-preserving equivalence, no universal architecture. Task reproduce finite checks, independent proof campaign and reconcile previous entries after Batch B and authorized review.

### PE-12 proof queue and evidence ledger

Extend existing groups A–G: MF-12-01–03 representational expressivity, 04–08 probability/DS/threshold and factual vs inferential evidence, 09–14 infinite closure/conditionalization/update algebra, 15–17 revision/quotients and 18 integrated obligations. Source differences not independent evidence. PE11-Q1 and Q5b verified in public 2020 wording during targeted fact-check; historical correct KLM2 and explicit smoothness, historical *5 and missing Cn confirmed in actual PDF, 2020 repaired. Exact public archive bibliography and wording checked, no original cited proofs examined, KOPS resolver unavailable. Prior 178 identifiers preserved and not requalified. No actual literature review, code, CI or official OI change.

**Historical stop (revision 7):** PE-01..12 extracted; Batch A 12/12, Batch B 0/20. All 196 grouped MF entries pending final qualification. Next Batch B PE-13 only after owner continuation and ordering; no S01–S12 restart or mathematical qualification campaign started.

## 15. PE-13 — Logical morphology, whole-argument form and semantic correspondence

Source [PE-13](PE-13-U04-meanings-of-form.md), Corcoran 2008 U04. All PENDING. LS2/4/5/8/9 applied. Exact 44 pages, full local fingerprint matching source-register prefix, selected PDF visuals, ScholarGPT bibliography. Historical and quoted author claims not independently corroborated.

### MF-13-01 — Form as entity, mapping, relation and quotient [D,P]
Equivalence ~ on X induces q:X→X/~; total map f induces equality-of-images equivalence. Many-to-many FormOf or schema match not necessarily function/equivalence; sharing schema nontransitive x:s1,y:s1+s2,z:s2. Task prove and specify object/representation semantics, operation preservation MF-10-15,12-02. PE-13 §2.

### MF-13-02 — Typed relation and tuple reification [D,P,X]
R⊆D1×...×Dn ↔ unary predicate on ordered product by application correspondence, not ontological identity. Unordered pair loses R(a,b) vs R(b,a); R(a,a) still two roles. Task prove lossless reification with role, arity, occurrence/multiplicity, no independent pairwise entailment. PE-13 §2; MF-01/02/09.

### MF-13-03 — Expression, interpretation and scope [D,X,C]
Composite string/sense/context, typed partial interpretation and denotation relations; expression/meaning/referent/act distinct. ∀x¬Pos(x) vs ¬∀xPos(x) over naturals incl0 false vs true; domains and quantifier scope separate. Ambiguity resolution vs reconceptualization, latter operation/profile-specific, no general theorem all propositions reconceptualizable. Task preserve occurrence and evidence, not infer from punctuation. PE-13 §§2–3; MF-02/03/12-01.

### MF-13-04 — Modal belief negation and seriality [P,X,F]
Q1 p.235 source neither implication: B¬p⇒¬Bp under nonempty accessibility, reverse fails mixed successors. Empty accessibility forward fails, inconsistent syntactic belief possible. 16 mask cases (4 forward,2 reverse failures), serial12 (0 forward,2 reverse). Task qualify modal/profile vs actual agents; predicate complement vs propositional negation equivalent classical total interpretation, may differ negative free logic non-denoting term. PE-13 §3; MF-07/11-09.

### MF-13-05 — Alternative constituent product and constraints [D,P,X,F]
Finite choice tuples ΠC_i, size ∏|C_i|, render may noninjective (empty/a twice yields4 tuples3 strings). Admissible subset joint grammar/type/coherence; two legitimate individual repairs can fail jointly. Source 72/96 slot products visually and enumeration checked; 6 distance readings x0,1,2 true vs false as source; no claim all candidate strings valid or distinct. Task formalize constraints/coverage and finite candidate generation, absence not negation. PE-13 §4.

### MF-13-06 — Many-sorted interpretation and guarded encoding [P,C]
Q2 source p.241 number-only vs proposition/pattern predication, not impossibility all one-sorted representations. Translate sorted ∀ and ∃ with unary sort guards on disjoint union, add appropriate domain/function/relation axioms; task exact model correspondence and nonempty sorts, avoid confusing encoding with ontology. PE-13 §4.

### MF-13-07 — Context abstraction, binding and reconstruction [D,P,X]
Typed hole contexts C[□], C[t]→∃x C[x] by valid existential introduction when fresh/substitutable and denoting. f(a,a) first/second/both holes different functions, evaluate at a same. Capture witness ∃x R(a,x) replacing a with x requires fresh binder y. Task proof of reconstruction and binding-safe abstraction, distinguish new consequence vs same meaning. PE-13 §5; MF-03/04.

### MF-13-08 — Induction instance and reconceptualization [P,X]
From second-order induction instantiate P(z)=z=0∨∃y z=S(y); basis equality, step witness y=x, conclusion every z zero or successor. Requires total S and admissible property instance; no induction countermodel {0,a}, S all→0. Task exact full/Henkin/comprehension or first-order schema conditions, tautological vs logical validity. PE-13 §5.

### MF-13-09 — Typed global renaming and canonical key [D,P,F]
Uniform bijective content-symbol renaming, fixed logical tokens, arity/sort/role and occurrence pattern. First-occurrence IDs on deterministic lossless ordered encoding: equality iff typed global renaming (matching ID bijection). Unordered premise sets need order-invariant normalization, not arbitrary traversal. 4374 permutation checks zero mismatch in ordered inclusion fragment. Task prove exact iff, alpha-binding scope and collision handling; not generic graph isomorphism. PE-13 §§6–7.

### MF-13-10 — Model transport and invariance of logical form [P,S]
Signature bijection σ, transported interpretation σM, satisfaction M⊨φ iff σM⊨σφ by structural induction; consequence, satisfiability, categoricity in corresponding model classes; fixed background must transported/invariant. Same form doesn't preserve truth under fixed actual interpretation. Task prove model correspondence, proof-rule equivariance separately, contrast model isomorphism. PE-13 §§6,10; MF-01/04.

### MF-13-11 — Whole-argument versus independent local forms [P,X,F]
Global premise/conclusion shared symbols and roles, not per-sentence patterns; P⊨P vs P⊨Q; P∧Q⊨P not reverse. 729 ordered inclusion arguments, global122 classes no mixed validity, local8 classes3 mixed. Task formalize ordered argument vs premise-set semantics and reified roles, prove lossy abstraction by MF-10-15. PE-13 §§6–7.

### MF-13-12 — Complete reachability for unary inclusion fragment [P,F]
U(i,j)=∀x(P_i→P_j), unrestricted unary interpretations incl empty, nonempty domain. Premise graph inclusion edges; validity iff reflexive transitive reachability. Countermodel singleton extension {d} iff reachable from conclusion source, else empty; premises true and conclusion false. 729 two-premise ordered triples/64 two-object interpretations, 357 valid/372 invalid, reachability zero mismatch. 46656 Cartesian bound not actual evaluation count. Task prove fragment completeness, extra constraints and nontransitive relation limits; no arbitrary graph entailment. PE-13 §7.

### MF-13-13 — Unique form versus schema instance and invalid pattern [P,X,C]
Profile-relative logical form under bijective renaming vs multi-schema matching. p→q,q⊢p invalid generic rule but equality symmetry instance a=b→b=a,b=a⊢a=b valid; invalid schema means exists invalid instance, not all. Sound schema all admitted instances valid, premises still separate. Task prove admissible substitution and role of logical vocabulary, distinguish logical vs truth-functional tautology; Q3 noncategorical set/argument wording and Q4 uniqueness scope. PE-13 §§6,8.

### MF-13-14 — Curried relation views and information loss [P,X,C]
R(a,b)=R_b(a)=R^a(b)=F_ab(R) under typed total interpretation; projection R→R_b loses other columns, all sections reconstruct. Source quotes four of nine analyses, not invent rest. Task prove operation-specific sufficiency and preserve relation/type identity, no adjudication of Chateaubriand ontology. PE-13 §9; MF-10-15,11-16.

### MF-13-15 — Applicability versus extension and evidence [D,P,X]
D_P applicability, T_P⊆D_P extension, out-of-domain vs true/false under complete bivalent valuation; unknown evidence distinct. Same T={a}, D={a,b} or{a,c}, b false vs inapplicable. Application property on tuples vs property of proposition having form, well-formed false claim remains form instance. Task prove domain/extension information loss, semantics and factual admission boundaries. PE-13 §9; MF-02/07/11.

### MF-13-16 — Proof, model and graph form correspondence [P,C,S,F]
Model isomorphism preserves all signature entities, term/formula satisfaction by induction; untyped topology ignores relation semantics, e.g. inclusion vs teaches chain. Proof transport requires rule equivariance, scopes and authorized premises; representation adequacy/decoder and operation commutation must be proved. Source vs new proofs and finite ledger PE-13 §§10–12. Task establish per-profile semantic/proof/graph equivalence, not infer universal graph validity, reconcile MF-10-15/12-17. No production changes.

### PE-13 proof queue and evidence ledger

Extend existing groups A–G: MF-13-01–06 typed representation, ambiguity and schemas; 07–08 binding/induction; 09–13 global form and logical invariance/fragment theorem; 14–16 relational views, applicability and proof/model transport. Q1–Q8 source qualifications and exact scope in PE-13 §11. Finite Python checks 729 arguments, 4374 permutation checks, modal 16 including serial subset12, two ACS products and six distance comparisons. Prior 196 IDs retained, not requalified. No actual literature review, code, CI or official OI change.

**Historical stop (revision 8):** PE-01..13 extracted; Batch A12/12, Batch B1/20. All 212 grouped MF entries pending final qualification. Next PE-14 U15 after owner continuation. S01–S12 ON HOLD.

## 16. PE-14 — Types, occurrences, realizations and identity preservation

Source [PE-14](PE-14-U15-meanings-of-word.md), Corcoran 2005 U15, one-page abstract. All PENDING. LS2/4/5/8/9 applied; exact source hash freshly calculated, entire page visually checked, ScholarGPT bibliography. Source counts verified; wider framework and original String Theory not examined. Extensions ours; MF-02-05 already records letter counts, retained not counted as independent confirmation.

### MF-14-01 — Typed positions and realization correspondence [D,P]
Σ alphabet, s finite word-type, O_s={(s,i):0≤i<|s|}, τ_s label; T_s identified realizations, f_t:O_s→R_t bijective label-preserving (order-preserving for sequential fidelity). Restricts to bijection per symbol, |R_t(a)|=|O_s(a)|. For k complete disjoint tagged copies total k|O_s(a)| and k|s|; projection fiber k. Distinguish physical ink vs tagged digital records, event vs artifact, type vs lexeme. Task prove conditions, partial/shared/empty cases, no ontological assumption. PE-14 §2; MF-02-05.

### MF-14-02 — Counts insufficient for faithful alignment [P,X,F]
letter four types six positions, multiplicities l1,e2,t2,r1, correct convention; equal histogram ab vs ba not same ordered form, total count ab vs aa not labels. 127 binary words length0..6 ×3 copy counts=381 profiles,3852 records, zero reconstruction/count mismatch in faithful generated copies. Task independent alignment/coverage proof, not infer real extraction validity from construction. PE-14 §§2–3,8.

### MF-14-03 — Histogram quotient, concatenation and combinatorial fibers [P,X,F]
H(st)=H(s)+H(t); positions concatenate via offsets and disjoint roles. Fixed h with sum n has n!/Πh(a)! sequences (permutation count divided by same-label permutations). 28 histogram classes over127 words,15 ambiguous,max20; all28 binomial checks pass,961 concatenation pairs pass. Histograms lose order, support sets lose multiplicity. Task proof, distinguish permutation equivalence vs symbol renaming, order and count operators. PE-14 §4,8.

### MF-14-04 — Ordered occurrence representation and operation congruence [P,X,C]
Parent/position/label with full contiguous domain and unique label per position reconstructs word; unqualified simple edges lose multiplicity, bag edges lose order. Histogram preserves length/count but not first-position edit: ab,ba same H, replace first with a yields ab,aa different H. Task formalize factorization and coverage, MF-10-15; no mandatory node/edge encoding. PE-14 §4.

### MF-14-05 — Shared term DAG and role-path unfolding [D,P,F]
For rooted finite acyclic ordered complete role-slot DAG, occurrence address role path; leaf c=1, internal c(v)=Σ_slots c(child), repeated child IDs count per slot. Induct on height; doubling d_(h+1)=pair(d_h,d_h) yields2^h leaves and2^(h+1)−1 unfolded nodes vs h+1 shared nodes. Seven depths0..6 path counts1..64 verified. Task exact path/label reconstruction, cycles and bounded semantics separately, no backend tests. PE-14 §4,8.

### MF-14-06 — Source identity versus content identity [D,X,C]
Equal bytes/hash not source instance identity (two files identical), no hash collision needed. Scope repository/revision/path/representation/coordinates or occurrence IDs; same span may host different typed syntax nodes; source artifact vs snapshot membership vs persistence distinct. Task define exact identity and provenance relation, no mandatory key scheme or uniqueness beyond declared scope. PE-14 §5; MF-02-03.

### MF-14-07 — Repeated-symbol edit alignment nonuniqueness [P,X,F]
Monotone label-preserving injection a^n→a^(n+k) has binomial(n+k,n) choices, one per selected target subset. For one insertion n+1; seven n0..6 cases1..7,total28 verified. Minimal edit plus old/new strings cannot determine historical correspondence; tie-break is policy, edit history may resolve. Task qualify constraints, alignment uncertainty, revision operation preservation, no universal diff theorem. PE-14 §5,8.

### MF-14-08 — Unit and normalization profile [D,X,F]
Bytes, code points, grapheme, glyph, lexer/model token and occurrence IDs distinct; Python é vs e+combining accent 1/2 code points,2/3 UTF8 bytes, NFC equal; ﬁ vs fi 1/2 code points,3/2 bytes,NFKC equal,NFC distinct. No glyph/grapheme/model token measurements. Physical one-unit-per-position claim conditional; normalization not universal semantic equivalence, preserve raw coordinates and version/profile. Task define unit and correspondence/offset domains. PE-14 §3.

### MF-14-09 — Lexical type, binding and use occurrence [D,P,X]
Partial b:UseOccurrences→BindingIDs differs from lexical τ. lambda x: (lambda x: x)(x) same name inner/outer uses different binders, AST structure parsed, scope reasoning analytic; f(x,x) shares binding yet two argument positions. Task binding-safe selective/uniform substitution, ordered roles, unresolved reference vs absence, no general resolver proof. PE-14 §5; MF-03/13-07/09.

### MF-14-10 — Evidence origins, repeated assertions and support multiplicity [P,X,C]
Repeated assertion occurrences may share origin; same content not proof shared or independent evidence. For same event E, P(E∩E)=p not p² generally; Boolean lineage e∧e=e, e∨e=e only for verified same root. Preserve separate occurrence traces, origin and support identities; merging content may erase alternate support and invalidation. Task prove typed provenance/operation preservation with source/authority/independence conditions; no numerical score. PE-14 §6–9, MF-09-14/10-23.

### PE-14 proof queue and evidence ledger

Extend existing groups A–G: MF-14-01–05 realization/representation/combinatorics; 06–09 version/identity/units/binding; 10 provenance. Q1 elementary counts confirmed under profile, Q2 physical/digital realization qualification, Q3 historical applications and prevalence unverified. Finite tests §8 exact counts and scope, no new paper review, code, CI or official OI change. Prior212 identifiers preserved, not requalified.

**Historical stop (revision 9):** PE-01..14 extracted; Batch A12/12, Batch B2/20. All222 grouped MF entries pending final qualification. Next PE-15 U16 after owner continuation. S01–S12 ON HOLD.

## 17. PE-15 — Equality, identity and operation-compatible equivalence

Source [PE-15](PE-15-U16-equality-and-identity.md), John Corcoran and Anthony Ramnauth (2013), U16 one-page abstract. All PENDING. LS2/4/5/8/9 applied, full exact file and visual check, hash prefix match, ScholarGPT bibliography. Tarski original edition not examined. Formal extensions ours, not attributed to source or claimed novel.

### MF-15-01 — Strict identity, denotation and uniqueness [D,P,X]
Δ_D diagonal; (x=z∧y=z)⇒x=y valid, antecedent satisfiable unless x≠y imposed. Source's "two things" presupposes distinct objects, not different names/variables. ∀x,y(C(x)∧C(y)⇒x=y) at most one, existence separate. Standard semantics no unique-name assumption. Task prove and distinguish plural wording, occurrence/denotation, open-world existence. PE-15 §2; MF-14-06.

### MF-15-02 — Typed magnitude equality and units [D,P,C]
For total exact m:D→M, E_m iff m(x)=m(y), equivalence, Δ⊆E_m, equality iff m injective. Injective unit transformation preserves kernel; rounding may coarsen, dimension and context/version matter, point/difference conversions distinct. Partial m equality restricted to defined domain; unknown not zero or unequal. Task prove and identify profile/measurement assumptions, no general physical scalar for all equivalences. PE-15 §3.

### MF-15-03 — Kernel refinement and factorization [P,X,F]
E_m⊆E_n iff unique h:im(m)→im(n) with n=h∘m; equal kernels iff h bijective. Every equivalence kernel of quotient map; intersection kernel of tuple, union not necessarily transitive, m=(0,0,1),n=(0,1,1) mixed chain fails. 27 maps on3 labels yield all5 partitions, counts3 universal,6 each remaining. Task proof, profile granularity and mixed equality, not ontology claim. PE-15 §3,9A.

### MF-15-04 — Object identity versus expression substitution [P,X,C]
Co-denoting terms 2+2 and4 replace in extensional arithmetic, syntactic/proof transformation nontrivial; fixed-object replacement trivial. Equality elimination R(b),a=b⇒R(a); binding/denotation/extensional profile required, quotation/belief not generally substitutive on reference. Equal-length segments [0,1],[2,3] differ contains0. Task exact substitution lemma, opacity and occurrence/authorization, source Q4. PE-15 §4; MF-07-06/13-07.

### MF-15-05 — Congruence and exact total/partial quotient [D,P,X]
For F:D^k→D, unique quotient Fbar commuting with q iff E compatible (coordinatewise equivalent inputs imply equivalent outputs), equivalently each argument substitution. Typed products/output equivalence generalization. Partial F requires domain saturated plus output compatibility to preserve/reflect definedness; a E b, F(a)=c, F(b) undefined fails. Task proof, output status and partiality distinction; MF-10-15 specialization. PE-15 §5.

### MF-15-06 — Counting compatible operations [P,F]
Finite partition sizes s1..sr, k-ary total compatible operation count product over input block tuples i of sum_j s_j^(product_l s_i_l), independent choices of output block and assignments. Partial adds one all-undefined choice per input block. n3 binary 98415 partition/table pairs,43191 compatible (19683 each extreme,1275 each2+1), zero factorization/substitution disagreement;320 partial unary pairs,164 compatible (64/28/24×3),zero mismatch. Task independently prove combinatorial formula and reproduce, no general semantic prevalence. PE-15 §§5,9B-C.

### MF-15-07 — Relational quotient and path lifting [P,X,C]
Existential vs universal relation projection agree iff relation constant on class tuples. a→b,c→d with b E c induces quotient a→[b,c]→d, original no a→d path; property-equivalence merge may introduce spurious path. True identity and extensional semantics different, absence of recorded edges not negative. Task define exact path lifting/correspondence and overapproximation, scope and roles, not universal ban on quotient. PE-15 §5; MF-12-17/13-16.

### MF-15-08 — Metric tolerance versus equivalence closure [P,X,F]
d(x,y)≤ε reflexive symmetric not generally transitive (0,1,2 ε1). Component closure may join 0,nε arbitrarily distant; path length n yields nε bound, not original tolerance. On 6 values,216 triples per ε1/2,8/16 transitivity counterexamples. Task qualify metric/profile and exact vs approximate/candidate matches, no clustering policy adopted. PE-15 §6,9E.

### MF-15-09 — Partial attributes and possible/necessary magnitude equality [P,X,C]
Common-known-field agreement not transitive A color red,size1; B size1,shape round; C color blue,shape round. Intervals [0,1],[1,2],[2,3] overlap adjacently not globally. Independent interval product: possible equality iff intersection nonempty, necessary iff same singleton; correlated constraints can alter criterion. Task prove and distinguish applicability, evidence/unknown, exact equality vs possible equality, global simultaneous constraints. PE-15 §6.

### MF-15-10 — Pure identity/disequality graph consistency and positive completeness [P,X,F]
Finite names, unrestricted nonempty domain, no unique names/functions/background, positive undirected graph and negative constraints. Consistent iff no negative within positive component; distinct element per component model. For consistent theory identity entailed iff same component; path witness or distinct-component model. 4096 theories on4 names,15 possible partitions,470 consistent,3626 inconsistent, zero graph/partition consistency mismatch. Task proof, cardinality/type/background boundaries and authorized inputs. PE-15 §7,9D.

### MF-15-11 — Exact negative identity entailment and open-world unknown [P,X,F]
Under MF-15-10 conditions disequality entailed iff negative edge across queried components. If no such edge, merge just those two components to model equality, keep separate to model disequality; unknown witnessed both. No negative transitivity; inconsistency separate from factual admission. 2820 queries,900 equal/1380 distinct/540 unknown,zero mismatches. Task prove/reproduce, constraint scope and evidence paths, not arbitrary absent edge→false. PE-15 §§7,9D.

### MF-15-12 — Geometric magnitude versus congruence and source scope [P,C,S]
Equal distinct nondegenerate segment halves, translation infinitely many equal length in unrestricted Euclidean domain; degenerate/infinite line caveats. Circle uniqueness proof at-most-one separate from existence. Isometry group orbit relation equivalence; segment congruence length equality, rectangle1×4 vs2×2 same area not congruent; triangle SSS proof pending. Units vs structured invariants, no theorem impossible numeric encoding. Tarski quotation/page claims only source reports, no original verification. Task exact geometry/group/measurement assumptions, source Q1–Q7 and typed equivalence transfer. PE-15 §§2,8–11.

### PE-15 proof queue and evidence ledger

Extend existing groups A–G: MF-15-01–04 identity/measurement/substitution; 05–07 congruence and quotient correspondence; 08–09 tolerance and uncertain evidence; 10–11 restricted equality graph completeness; 12 geometry/source scope. Exact finite checks PE-15 §9; 98,415 total operation/partition pairs,320 partial pairs,4096 constraint theories and2820 consistent-theory queries,27 maps,432 tolerance triples. All previous222 identifiers retained, not requalified. No actual literature review, code, CI or official OI change.

**Historical stop (revision 10):** PE-01..15 extracted; Batch A12/12, Batch B3/20. All234 grouped MF entries pending final qualification. Next PE-16 U02 historical reprint after owner continuation. S01–S12 ON HOLD.

## 18. PE-16 — Historical implication reprint, scope-aware consequence and admissible contexts

Source [PE-16](PE-16-U02-meanings-of-implication-reprint.md), Corcoran 1993 reprint of U01 1973. All PENDING. LS2/4/5/8/9 applied. Exact files both reopened; full SHA-256, U02 all nine rotated spreads visually read, U01 extracted text and targeted visuals. Same work, not independent corroboration. PE-01 MF-01-01..12 retained; only additional refinements below. Targeted external bibliography and Fermat history, no broader review or proof reading.

### MF-16-01 — Edition-aware locator correspondence and reference integrity [D,X,C]
U01 article pp59–76, U02 pp85–100 (nine spreads include adjacent chapters pp84,101). Same work distinct manifestations. Original p71 examples(8),(9), reprint p97(7),(8) but stale reference9; exact visual confirmation. Mapping of locators partial/typed, not fixed page offset, preserve original and corrected targets. Issue25 favored vs database24, Tarski reference1946 vs1956, twelve source senses vs external abstract13, notes/references/translation metadata. Task formalize versioned locator relations and check crossref existence and intended identity separately, no independent source count. PE-16 §§1–2.

### MF-16-02 — Material evaluation cannot determine all-model consequence [P,X,F]
A⊨_K B iff K∩(A\B)=∅; implies actual material conditional only if actual point in K. At p=q=true, p,p and p,q same pair truth inputs but different entailment, no universal Boolean truth-function of actual pair represents consequence. Singleton K extensional coincidence not intension/proof equivalence. 1024 finite extension/actual-point profiles,444 material true but nonconsequence,0 converse violation. Task prove and specify semantics; extend MF-01-01/03/04. PE-16 §4,9A.

### MF-16-03 — Categoricity, sentence settlement and proof-calculus scope [P,S,C]
Nonempty categorical model class and isomorphism-invariant bivalent sentence imply T⊨φ or T⊨¬φ, not both; proof constant satisfaction. Does not determine which or yield effective proof. Full second-order PA categoricity standard example pending precise proof, first-order PA not same, noncategoricity not proof particular independence. Sound/complete classical FOL entailment and derivability coincide over matching model class. Source proper inclusion retained with qualification; no Goldbach solution/status claim. Task independent exact metatheorem references/proofs. PE-16 §4; MF-01-03,13-10/16.

### MF-16-04 — Cross-scope cut and union/intersection laws [P,X,F]
A⊨_K B, B⊨_L D imply A⊨_{K∩L}D, not generally union. Single implication on K∪L iff holds both; antitone in model family. Witness K={110,111},L={100,111} for p,q,r, overlap nonempty, p⇒r fails union. 65536 scope pairs,4096 eligible,0 intersection failures,3072 union failures;2800 eligible overlapping,2100 union failures. Empty intersection vacuous, aligned ambient model/signature/context required. Task proof and typed graph cut with model scope certificates, distinct premise-union vs model-union. PE-16 §5,9B; MF-01-11.

### MF-16-05 — Substitutional coverage and query-relative countermodel hitting [P,X,F]
Only named element0 in D={0,1}, P={0,1},Q={0}: all available named substitutions satisfy P→Q, universal fails. 48 two-object profiles,6 substitution false positives,0 false negatives. For S⊆K sampled/realized interpretations, agreement on Q implication queries iff S hits every nonempty K∩(A\B) for Q. If each singleton expressible as query countermodel, forces S=K; otherwise smaller possible. Task prove and specify uniform typed substitutions, variable capture/quantificational closure, no finite-test universal extrapolation. PE-16 §6,9C; MF-01-09/10,12-02.

### MF-16-06 — Greatest sufficient context and nonvacuity [P,X,C]
For event sets A,B,C⊆K, A∩C⊆B iff C⊆H=(K\A)∪B. H unique greatest/weakest sufficient event, A∩H=A∩B, nonvacuous sufficient context exists iff A∩B≠∅. Trivial C=A→B, C=B or ∅ not intended explanation or authorized premise; actual context truth/evidence separate. Eight Boolean truth-asserting contextual cases, failure witness(1,0,0) in (A,B,C). Task formalize order, noncircularity and contextual admission, not unique recovery. PE-16 §§5,7,9E; MF-01-07/08.

### MF-16-07 — Greatest sufficient context in restricted observation field [P,X,F,C]
Π equivalence partition of K, all saturated subsets expressible. C*=union blocks disjoint from bad=A\B; unique greatest sufficient saturated context. Nonvacuity possible iff C*∩A≠∅; refinement of Π can only enlarge C*. Example Π={{u,v},{w}}, A={u,w},B={w}, H={v,w},C*={w}; A={u,v},B={v} yields no nonvacuous restricted context. 320 A,B/partition profiles,2560 candidate masks,959 sufficient saturated occurrences,149 nonvacuous profiles,0 max/nonvacuity mismatch. Task proof, actual expressibility and restrictions, compare PE-20 later, no abduction solver. PE-16 §7,9D; MF-12-02.

### MF-16-08 — Truth-assertion versus partial definedness presupposition [D,P,X]
Boolean F=A∧(A→B)=A∧B; false A gives F false and negation true. Toy partial G defined B only when A true, undefined otherwise; strict negation preserves definedness. Technical presupposition as definedness not identical to assertion/pragmatic commitment. Source note p93 (original pp67–68) genuine conditional truth-valued only when A true yet not presupposing A, tension under literal criterion; qualify semantics, no universal counterfactual claim. Task distinguish undefined/unknown/false and typed syntax vs meaning, original linguistic theory later. PE-16 §8.

### MF-16-09 — Temporal proof evidence, announcement and as-of scope [D,X,C,S]
1973 FLT passage retained; reprint p91 editor note reports June1993 announcement; later gap and corrected May1995 papers verified bibliographically, proofs not read. Ann(a,φ,t), artifact/version π, Check_R(π,Γ,φ), publication, agent/time support, semantic truth distinct. Invalid π not refutation, announcement not proof, checked conditional theorem not fact absent supported premises. As-of records filter record time and event scope, append history may accompany nonmonotone acceptance; not all historical knowledge inferable. Task formalize version-aware lifecycle and verify exact proof/authority semantics, no invented proof status. PE-16 §3; MF-01/06/14-06/10.

### PE-16 proof queue and evidence ledger

Extend existing groups A–G: MF-16-01/09 version/provenance and temporal proof evidence; 02–05 logical consequence/scope/coverage; 06–07 context sufficiency and expressibility; 08 partial presupposition. Q1–Q10 in PE-16, edition-specific corrections preserve original text. Finite tests §9 (1024 actual-point profiles,65536 scope pairs,48 coverage cases,320 restricted-context profiles/2560 masks,8 contextual truth triples). Prior234 IDs preserved and not requalified. Targeted web metadata and historical fact checks only, no literature-review execution, code, CI or official OI change.

**Historical stop (revision 11):** PE-01..16 extracted; Batch A12/12, Batch B4/20. All243 grouped MF entries pending final qualification. Next PE-17 U08 after owner continuation. S01–S12 ON HOLD.

## 19. PE-17 — Conditions, consequence, joint constraints and typed relational semantics

Source [PE-17](PE-17-U08-conditions-and-consequences.md), Corcoran (2007), U08 eight-page manuscript. All PENDING. LS2/4/5/8/9 applied, full text and p4 visual inspection, exact hash prefix match, ScholarGPT same title/author but indexed 2022 manifestation, not DOI of supplied 2007 manuscript. Source definitions distinct from our proofs.

### MF-17-01 — Satisfaction/application and necessity/sufficiency converses [D,P]
Sat⊆D×C, App inverse; E(P) extension. P sufficient for Q iff E(P)⊆E(Q) iff Q necessary for P and Q consequence of P in attributive material sense. Sat(x,P) plus inclusion gives Sat(x,Q), reverse generally invalid. Typed directions and common interpretation required, geometry square/simple quadrangle assumptions. Task prove incidence and direction preservation, not cause or symmetry. PE-17 §§1–2.

### MF-17-02 — Joint sufficiency, separate necessity and minimal conditions [P,X,C]
J(S)=intersection of constituent extensions, empty intersection D. Each necessary for Q iff E(Q)⊆J(S); joint suff iff J(S)⊆E(Q); both iff equality. P∧Q→R not independent P→R,Q→R; P∨Q witness joint sufficient but not individually necessary. Finite inclusion-minimal sufficient sets checked by each single deletion via monotonicity; may multiple, cardinality minimal different, vacuity separate. Task prove and preserve joint roles and relevance. PE-17 §2; MF-01-12/09.

### MF-17-03 — Extensional preorder, strict consequence and Boolean boundaries [D,P,X]
Inclusion preorder on conditions, quotient by same extension is poset, not identity of intension. Strict proper inclusion irreflexive/transitive; deleting only object identity pairs from preorder fails transitivity for distinct coextensional P,Q. Full powerset Boolean lattice, top D/bottom∅, complement reverses inclusion within common bivalent D; expressibility not automatic, empty D all collapse. Task proofs, closure and no unsupported negative/strict path. PE-17 §3; MF-13/15.

### MF-17-04 — Material, intensional and logical condition consequence [D,P,X]
Fixed M universal inclusion vs background model family vs pure logical validity; if M∈K_T⊆K_all, entailment transfers down scope, not converse. Analytic meaning postulates possible representation, not arbitrary T equivalent to analyticity. Domain restriction preserves inclusion with restricted extensions; converse hides counterexample. Logical compositional P∧R→P vs opaque predicate same extension. Task declare interpretation, logical signature, coverage and scope. PE-17 §§3–4; MF-01/04/16.

### MF-17-05 — Exact uncertainty bounds for independent extension completions [P,X,F]
L_P⊆E(P)⊆U_P, L_Q⊆E(Q)⊆U_Q, independent all interval completions. Certain inclusion iff U_P⊆L_Q; possible iff L_P⊆U_Q; impossible if latter fails, otherwise unknown if not certain. Extremal witnesses; correlated same predicate can invalidate criteria. 729 profiles on3 objects,4096 completion-pair evaluations,125 certain/217 impossible/387 unknown,0 mismatch. Task proof, correlations, inconsistency, actual vs observed coverage. PE-17 §§4,9B.

### MF-17-06 — Betweenness argument-role defect [P,X,F]
Source p4 printed (c<b<a)∨(a<b<c) for first between second/third; actually b middle. Intended (b<a<c)∨(c<a<b), strict numeric order. Source example(2,1,3) contradicts wording, (1,2,3) false intended true printed. Visual confirmation;64 triples on4 values,8 intended-only/8 printed-only/48 neither/0 both. General each2*C(n,3), equal counts no semantic correspondence. Task proof and role permutation tests; no claim published version same error. PE-17 §§5,9A.

### MF-17-07 — Proportionality and definedness [P,X,F]
For rational/real ratios a/b=c/d iff ad=bc when b,d nonzero. Cross multiplication alone can accept undefined ratios (1,0,2,0). 625 integer quadruples,400 defined exact Fraction comparisons pass,225 undefined,65 cross-product true. Task domain/unit/partial operation semantics, not source error if positive-number convention. PE-17 §§5,9E; MF-15-05.

### MF-17-08 — Polyadic joint relation versus binary projections [D,P,X,F]
Ordered typed R⊆product; even/odd parity ternary relations on bits each4 disjoint tuples, each pair projection full4 pairs, join8. Cannot reconstruct arbitrary joint membership from pair projections; require lossless join or role-preserving reification, not ban binary carrier. Six projections enumerated; join analytic. Task prove and distinguish graph representation vs abstraction. PE-17 §§6,9D; MF-13-02/14-05.

### MF-17-09 — Unary conjunctive-rule, denial and existence fragment consistency [P,F]
Finite unary alphabet V, positive rules ∧S→h, denials ¬∧N, existential ∃∧E, unrestricted nonempty domain, no cross-individual constraints. Least positive closure cl(S) valid type iff no denial subset; T consistent iff cl(empty) and each required seed closure valid. Canonical witness per existential or one base individual, proof necessity/sufficiency. 4096 theories (6 rules incl3 joint,3 denials,3 existence),255 nonempty type-set semantic models,2240 consistent/1856 inconsistent,0 mismatch. Task exact proof and bounds, no general FOL claim. PE-17 §§7,9C.

### MF-17-10 — Exact conjunction inclusion, null and existence queries [P,X,F]
Consistent T of MF-17-09: T entails ∀x(∧S→h) iff h∈cl(S) or closure forbidden; entails null ∀x¬∧S iff forbidden. Countermodel append fresh individual cl(S) if valid and missing h. Existential entailment lead iff S⊆cl(empty) or S⊆some required seed closure (canonical model proof, not separately enumerated). 53760 inclusion queries,36840 entailed (22176 vacuous/14664 realizable),16920 not;17920 null queries,7392 entailed/10528 not,0 mismatch. Null not factual support, possible existence not established. Task independent proof, query witnesses and scope, relation to MF-13-12/06-09. PE-17 §§7,9C.

### MF-17-11 — Attributive versus causal consequence [D,P,X,C]
Inclusion not temporal production or intervention. Toy observationally identical models X:=U,Y:=U vs X:=U,Y:=X; intervention X:=1 at U=0 gives differing Y, so observational inclusion doesn't identify causal effect. Source temporal precedence generality not proven, Dewey quotes not independently verified; combustion example illustrative not universal chemistry law. Task declare causal semantics and identify evidence, no chosen causal engine. PE-17 §8.

### MF-17-12 — Instrumental conditions, possible and guaranteed outcomes [D,P,X,C]
Typed Act(s,a,s') transitions, applicability and goal separate; exists goal outcome vs all possible outcomes goal, require nonempty outcomes for guarantee. Two outcomes good/bad witnesses possible≠guaranteed; alternative means not necessary, plan not actual execution. Knowledge requires epistemic evidence not instrument label. Task qualify temporal/action model, authorization, uncertainty and causal relation distinct. PE-17 §§8–10.

### PE-17 proof queue and evidence ledger

Extend existing groups A–G: MF-17-01–04 typed condition semantics, 05 uncertainty, 06–08 role/partial/joint representation, 09–10 restricted graph-native semantic completeness, 11–12 causal/instrumental boundary. Source qualifications Q1–Q8 including visually verified betweenness error. Exact finite checks PE-17 §9:64 triples,729 bound profiles/4096 completion pairs,4096 theories/53760 inclusion and17920 null queries, parity projections,625 ratio quadruples. Prior243 IDs preserved, not requalified. No broad literature review, code, CI or official OI changes.

**Historical stop (revision 12):** PE-01..17 extracted; Batch A12/12, Batch B5/20. All255 grouped MF entries pending final qualification. Next PE-18 U09 after owner continuation. S01–S12 ON HOLD.

## 20. PE-18 — Counterarguments, quantified witnesses and refutation coverage

Source [PE-18](PE-18-U09-counterarguments-and-counterexamples.md), Corcoran 2010 English translation, U09 five pages. All PENDING. LS2/4/5/8/9 applied, full text plus pp4–5 visual check, hash prefix match, ScholarGPT bibliography. Spanish original not collated. Source definitions and our mathematical extensions separated.

### MF-18-01 — Principle of fact and scope-qualified principle of form [D,P,X]
Invalid_K(Γ,φ) iff admissible model satisfies all Γ and falsifies φ. Actual true premises/false conclusion establish invalidity if actual model admitted. Same-form transport requires validity-preserving global typed renaming and aligned/transported background, not arbitrary local skeleton. Fixed intended arithmetic consequence may differ from pure logical invalidity. Task proof and certificate profile, MF-13-09/10/13, MF-16-04. PE-18 §2.

### MF-18-02 — Three counterargument patterns and six source examples [P,X,F]
Shapes ((P(a)→∀P);∀x(x≠a→P)), ((P(a)→(P(a)∧Q(a)));Q(a)), (S⊆M,T⊆M;S⊆T). Source 0/positive→1/even, 2→1 in prime/even, rectangle→triangle under inclusive Euclidean definitions; premise truth and conclusion falsity independently justified analytically. Three-element exact enumerations24/192/512 interpretations, bad9/48/61. Task verify whole-form mapping and domain assumptions, not empirical frequency or bounded proof of arithmetic. PE-18 §§3,9B.

### MF-18-03 — Counterargumentation as witness-restricted equivalence [D,P,F]
For F equivalence on interpreted arguments and W all-true-premises/false-conclusion witnesses, C(u,v) iff u∈W and u F v. Domain and self loops exactly W; range saturation of W; C∘C=C, transitive, reverse edge iff target∈W given edge, restriction to W equivalence; global symmetry iff W union of F-classes. Predicational counterargument iff ∃ target iff W. 15 partitions×16 masks=240 profiles,960 edges,146 asymmetric, algebra assertions pass. Task proof, actual truth/form certification separate, provenance not independent evidence. PE-18 §4,9A.

### MF-18-04 — Counterargument-method coverage and discovery completeness [P,X,C]
For candidate library L, invalid F-class refutable by method iff it meets verified witness set W∩L; absence not validity unless every queried invalid class represented or independent proof. Semantic countermodel may exist without available natural-language substitution. Monotone saturation as witnesses admitted under fixed profile, correction can withdraw. Task exact class coverage, no unrestricted decidability or discovery guarantee. PE-18 §5; MF-16-05.

### MF-18-05 — Minimal manipulation as constrained witness optimization [D,P,X,F]
Finite feasible witnesses L∩[a]_F∩W, minimize declared cost; nonempty finite guarantees minimum, ties possible, no feasible not valid, metric not cause/repair. Hamming cube distance=shortest unit-flip path if all vertices traversable, first radius hitting bad set; constrained traversal can differ. 2048 bad-set/seed profiles, BFS/exhaustive agree,576 ties,8 empty,dist0/1/2/3 counts1024/896/112/8. Task qualify syntactic vs model changes, permitted paths, costs and proof, source maxim heuristic. PE-18 §5,9E.

### MF-18-06 — Counterexample and proexample duality for categorical quantifiers [D,P,F]
W-=S\P,W+=S∩P. Universal affirmative iff W- empty, universal negative iff W+ empty, existential affirmative iff W+ nonempty, existential negative iff W- nonempty. Dual A↔¬O,E↔¬I; empty subject both universals true and existentials false without import. Source narrow universal affirmative terminology preserved, unified witness extension distinct.64 profiles on3 elements, all direct/witness tests match,8 empty subjects,8 both universal/18 both existential. Task proof, applicability, typing and witness direction. PE-18 §6,9C.

### MF-18-07 — Proposition equivalence versus witness-preserving rephrasing [P,X,C]
Logically equivalent universal statements may have different witness objects: ∀x(x≠a) and ∀x(x≠b) always false with denoting constants, disjoint witness sets when a≠b. Pointwise equivalence in fixed bivalent D iff equal failure sets; or explicit domain bijection preserving failure. Source virtual-counterexample term may support proposition refutation but does not guarantee identity of witness. Conditional subject rephrasing preserves matrix pointwise. Task prove transformation and typed locator/witness correspondence. PE-18 §7; MF-13-10/16,15-05,17-06.

### MF-18-08 — Exhaustive coverage versus one-sided witness inference [P,X,F]
One verified violation refutes universal, one verified satisfying instance establishes existential. Full finite domain enumeration plus all matrix checks establishes universal or refutes existential; source blanket “never” qualified to nonexhaustive examples. Unobserved independently free matrix values permit both completions when no violation known; background may settle without coverage.27 partial profiles on3 objects,64 completions,19 refuted/7 unknown/1 verified,0 mismatch. Task coverage proof, dual quantifiers and relation to forthcoming PE-19, not universal finite sample extrapolation. PE-18 §8,9D.

### MF-18-09 — Actual unknown witness and temporal detection scope [D,X,C]
Existence of witness not knowledge/admission. Source undetected-cancer example illustrative, empirical truth not independently verified. Detector/system, cutoff event time and observer/record time differ; newly known witness can establish past nondetection with appropriate evidence, missing record not negative proof. Toy observed a passes, unobserved b actual fails vs passes completion. Task epistemic/time/authority semantics, no clinical claim. PE-18 §8; MF-16-09.

### MF-18-10 — Proposition-domain self-counterexamples [P,X,C]
Under typed bivalent proposition domain containing true/false examples and universals U=all true,V=all false, both U,V false; U self-counterexample, V not self-counterexample for all false but counterexample for U. Four-object toy truth assignment1,0,0,0 illustrates consistency of limited case only. Self edge legitimate, no universal truth construction or resolution of liar. Task stratification/domain and self-reference scope. PE-18 §8; MF-05,14.

### MF-18-11 — Verified refutation certificate and admission boundary [D,P,C]
Counterargument requires independently established model admissibility, all premises truth, conclusion falsity and form correspondence for transported argument; object witness alone to universal conclusion insufficient unless premises true in same model. Keep candidate, exact model/assignment, proof of coverage, verification receipt, authority, source occurrence and result separate. Failure to find witness not proof absence; bad proof artifact not refutation. Task certify exact graph representation and negative-result status, no implementation selected. PE-18 §§2,5,10–11; MF-04/16/17.

### PE-18 proof queue and evidence ledger

Extend existing groups A–G: MF-18-01–04 form/witness algebra/coverage; 05 minimal search; 06–08 quantified witness correspondence and exhaustive verification; 09–11 epistemic scope and admission. Q1–Q10 in PE-18, no literal error in six examples, final quantifier asymmetry qualified. Executed tests §9:240 relation profiles, three shapes24/192/512,64 categorical profiles,27 partial profiles/64 completions,2048 minimal-distance profiles. Prior255 identifiers preserved, not requalified. No broad literature review, code, CI or official OI changes.

**Historical stop (revision 13):** PE-01..18 extracted; Batch A12/12, Batch B6/20. All266 grouped MF entries pending final qualification. Next PE-19 U10 after owner continuation. S01–S12 ON HOLD.

## 21. PE-19 — Complete enumerative induction, coverage and termination boundaries

Source [PE-19](PE-19-U10-complete-enumerative-inductions.md), Corcoran 2006 U10 one-page abstract. All PENDING. LS2/4/5/8/9 applied, full visual/text review and exact hash prefix match, embedded annotation p165, ScholarGPT bibliography and targeted publication lists support pp165–166; original issue not collated. Source COM/INC independently reconstructed, omega boundary not fully proved.

### MF-19-01 — Complete induction sentence and naming coverage [D,P,X,F]
Classical FOL equality, n≥1 constants c_i, δ_n(x)=∨_i x=c_i, D_n=∀xδ_n(x). D_n iff names denote every domain object; not unique names or exact n objects. Pairwise distinct plus D_n gives exact n; k equality classes plus coverage exact k. Uniform free substitution binding-safe.312 denotation/predicate profiles on3 elements,n1..3,48 covered,51 named-only false positives among264 noncovered,0 covered. Task proof, language/term/sort and identity assumptions. PE-19 §§2,5,9B.

### MF-19-02 — Theorem COM: finite enumerative completeness [S,P]
n-complete(T) iff T⊢D_n. Necessity each δ_n(c_i) logical theorem by reflexivity/disjunction; apply n-completeness. Sufficiency assume all φ(c_i) and D_n, arbitrary fresh y, disjunction of y=c_i, equality substitution yields φ(y) in each branch, universal generalization. Standard calculus and closed premises required; not proof search guarantee or completeness of theory deciding every sentence (singleton P unknown). Task independent verify original theorem/proof and exact side conditions. PE-19 §3.

### MF-19-03 — Theorem INC: finite enumerative inconsistency [S,P,X]
n-inconsistent iff T⊢¬D_n. If ¬D_n use δ_n instances; conversely witness all φ(c_i) plus ¬∀φ, assume D_n and apply COM proof, contradiction, negate D_n. Classical ¬D_n means some unnamed object. T∪{D_n} inconsistent iff T⊢¬D_n; ordinary consistency compatible (two-element model one name). Task proof, inconsistency/epistemic distinction. PE-19 §4.

### MF-19-04 — Four metatheoretic coverage statuses [P,X,F]
COM/INC not complements. Consistent T: closure entailed, nonclosure entailed or neither; mixed models witness neither. Inconsistent T both, not factual coverage. 16 structures fixed two-element D,2 constants,one unary predicate;65536 families (incl empty), six matrix tests incl δ;255 cover-only/255 noncover-only/65025 mixed/1 empty,zero disagreement with semantic D_n/¬D_n.393216 matrix-family profiles, not exhaustive syntax/actual proof search; analytic theorem broader. Task prove under sound complete semantics and distinguish unknown from negative. PE-19 §§5,9A.

### MF-19-05 — Query-relative domain closure [P,X,C]
Global D_n necessary for theory-wide COM because δ expressible, not for individual universal already derivable. Restricted ∀x(G→δ_n) plus every named instance of G→P yields ∀x(G→P), require relevant membership/applicability and coverage. Non-G absence not false without proof. Task sorted scopes, local closure and comparison MF-16-05/18-08. PE-19 §6.

### MF-19-06 — Representative completeness under invariant predicates [P,X,F]
E equivalence on D, R hits every class, P E-invariant ⇒ P true on R iff true on D. If all saturated predicates expressible, coverage necessary for uniform guarantee (omitted class complement). Noninvariant predicates fail despite coverage; tuple queries need admissible tuple-class coverage and invariance, no independent-coordinate assumption.3840 partition/R/P profiles on4 elements,1504 invariant,89 covering/151 noncovering partition-R pairs,0 invariant false positives under coverage,all missing pairs have invariant counterpredicate,158 noninvariant false positives despite coverage. Task proof and relation to MF-15-05/16-05/17-08. PE-19 §§6,9C.

### MF-19-07 — Reachable-set coverage certificate [P,X,F]
Fixed G,r, candidate S contains r and all outgoing successors from S ⇒ Reach(r)⊆S (path induction); path from r for every s∈S ⇒ S⊆Reach; together exact equality. Closed overapprox possible, observed missing edge invalidates actual coverage, root reach not all source inventory.512 directed graphs incl loops×3 roots×8 subsets=12288 profiles,2688 closed,1536 exact,1152 strict overapproximations,0 mismatch. Task proof, complete adjacency and extraction correspondence, no backend validation. PE-19 §§7,9D.

### MF-19-08 — Finite termination versus semantic completeness [D,P,C]
Finite fixed V, monotone traversal and complete terminating local enumeration ⇒ at most |V|-1 new vertices after root; fixed point relative to admitted operations not domain exhaustion. Budget stop not fixed point; source/version, relevant universe, representative map, identity, coverage evidence and instance results separate. Universal/negative admission requires coverage or independent proof; missing data not global negation. Task formalize certificate and termination conditions, no production schema. PE-19 §7; MF-06-09/18-11.

### MF-19-09 — Omega-instance and non-reducibility boundaries [D,S,P,X,C]
Numeral terms s^k(0) distinct from finite names; omega-complete/omega-inconsistent definitions analogues, ordinary induction separate. Compactness with fresh d≠each numeral and standard model gives unnamed element, not source's exact theorem. Scoped proof INC no single σ in L(0,s,P): T={P(each numeral)}∪{¬∀P} omega-inconsistent but ordinary model N∪{*}; each finite subset standard numeral-exhaustive model, omega-consistent. Finitary proof of σ would transfer to finite subset, contradiction. Task verify compactness/finitarity and original exact narrower signature; source second-order and exact non-reducibility statements pending, not full proof. PE-19 §8.

### MF-19-10 — Scoped omega-completeness non-reducibility with fresh predicates [P,S,C]
For classical FOL language with infinitely many independent unary predicates and numeral terms, suppose σ characterizes omega-completeness for all theories. Full theory of numeral-exhaustive standard M omega-complete, so M⊨σ; pick unused P, compactness yields σ-model with unnamed d; assign P exactly numeral denotations. Theory {σ}∪{P(each numeral)} entails σ but not ∀P by model, not omega-complete. Contradiction. Not proof for source exact finite signature; compactness standard result pending qualification, no algorithmic assertion. Task independently verify proof and scope, source 1997 abstract later. PE-19 §8.

### PE-19 proof queue and evidence ledger

Extend existing groups A–G: MF-19-01–04 domain exhaustiveness and source theorems; 05–06 query/representative coverage; 07–08 graph certificate and termination; 09–10 omega boundaries. Q1–Q8 in PE-19; exact finite tests §9 (65536 families,312 denotation profiles,3840 representative profiles,12288 reachability profiles). Prior266 IDs preserved, not requalified. Targeted metadata only; no broad literature review, code, CI or official OI changes.

**Historical stop (revision 14):** PE-01..19 extracted; Batch A12/12, Batch B7/20. All276 grouped MF entries pending final qualification. Next PE-20 U11 after owner continuation. S01–S12 ON HOLD.

## 22. PE-20 — Exact information recovery, informational overlap and decomposition

Source [PE-20](PE-20-U11-information-recovery-problems.md), Corcoran 1995 U11,22-page supplied text, LS2/4/5/8/9 applied; full text plus pp17–18 visual inspection, actual hash matches prefix, ScholarGPT W2117487425 metadata confirms Theoria10(24):55–78. Printed edition not collated. All PENDING. Source claims and independent proofs distinguished.

### MF-20-01 — Exact recovery interval and logical information order [D,P,F]
For p⊆c in common Boolean semantic W, recovery c∩s=p iff p⊆s⊆h=(W\c)∪p. P strongest,H=C→P weakest; H=P iff c=W. Failure sets F_P\F_C⊆F_S⊆F_P; optional overlap subset F_C. Full finite powerset count2^|W\c|.81 pairs on4 worlds,256 solutions,0 disagreement. Task proof, expressivity, equivalence vs occurrence; no recovery of unknown P from C alone. PE-20 §2,11A; MF-16-06/07.

### MF-20-02 — All-solutions parametrization and interval isomorphism [P,F]
Every solution S=C1∧H with C⊨C1. Map s↦c∪s to [c,W], inverse t↦t∩h; both compositions identity by distributivity. Boolean operations expressible; order preserving in extension order. Tested all81 recovery pairs. Task verify algebra and restricted profile, not explanation uniqueness. PE-20 §2.

### MF-20-03 — Independent recovery existence, examples and counts [P,X,F]
Mutual nonentailment iff both set differences nonempty, invariant under complement; not consistency/statistical independence. Independent recovery iff p⊊c⊊W and c nonempty; s\c nonempty, c\s=c\p. Full powerset count2^|W\c|-1 when feasible.50/81 feasible,110 solutions. Source §2.2/2.3 general classes need more than mutual nonimplication: B=¬A counterexample; primitive illustrative cases correct. Source §1.1/2.1 intuitive limit finite disjunction not exact existential without coverage; unlisted witness. Task proof and language scope. PE-20 §3; MF-19.

### MF-20-04 — Informational connectedness as failure-set overlap [D,P,X]
Conn iff informative common consequence iff A∨B not valid iff F_A∩F_B nonempty under Boolean closure. Strongest common consequence disjunction. Symmetric, self iff informative, generally nontransitive; contradiction connected all informative, tautology isolated. Strengthening preserves connected, weakening preserves unconnected; same actual-model falsity sufficient. Independence orthogonal. Task proof and form/scope checks, not topology or probability. PE-20 §4.

### MF-20-05 — Unique complement theorem and conjunction synergy [S,P,X,F]
Exact recovery and unconnected iff c∩s=p,c∪s=W iff s=h. F_S=F_P\F_C, unique modulo equivalence. If informative strict consequence C of P then both C,H informative and unconnected, P conjunction. Tautological strict consequence insufficient for reduction. Joint unconnected A=p,B=p→q entails q neither alone; no information beyond joint premises.81/81 complements checked. Task independent proof/source terminology, logical vs epistemic recovery. PE-20 §4.

### MF-20-06 — Overlap graph versus joint information [P,X,C]
Failure sets {1,2},{2,3},{1,3} pairwise overlap but triple empty, clique no common informative consequence. Any finite simple graph representable as intersection graph by world per edge and private world per isolated vertex, no unique underlying semantics. Task proof, joint witness provenance and correspondence, no adopted schema. PE-20 §4; MF-17-08.

### MF-20-07 — Exact recovery under restricted expressivity [P,X,F]
All saturated subsets of partition Π expressible as supplements. Feasible iff no block meets both p and c\p; strongest L union blocks meeting p, weakest U union blocks avoiding c\p; all saturated [L,U], count2^(#blocks disjoint c). Unconnected possible iff H saturated.1215 profiles,817 feasible,398 not,1504 solutions,551 unconnected feasible,0 mismatch. Task proof, actual expressibility and source recoverability, extends MF-16-07. PE-20 §5,11B.

### MF-20-08 — Successor axioms, orbit and independence [S,P,X,F]
Full SOL total s,0,nonempty D: IA iff orbit0 exhausts; ZA+SA distinct iterates infinite; all three categorical. Cycle through0 violates ZA only, tail into fixed point violates SA only, N plus disjoint fixed point violates IA only. IA∧¬ZA implies SA (finite cycle), hence not complete independence.288 functions n1..4 all-subset/orbit checks match, no 110/111 finite patterns, explicit infinite examples required. Task exact historical signature and semantics, no first-order categoricity claim. PE-20 §6.

### MF-20-09 — Targeted redundancy removal and independence notions [P,X,F]
C=∀x(s(x)=0→I(x)), I local injectivity; both ZA/SA entail C. ZSA=∀x(s(x)≠0→I(x)); ZA∧ZSA≡ZA∧SA, ZSA doesn't entail C, not all overlap removed. Pairwise vs systematic vs complete independence; complete entails pairwise connected via joint false pattern. p,q,p↔q pairwise independent but not systematic.288 finite successor replacement checks pass. Task proof, induction residual property quantification/profile. PE-20 §6.

### MF-20-10 — Cumulative conditional transformation as failure partition [S,P,F]
K_i prefix conjunction, B_i=K_(i-1)→A_i; failure set first failing index, pairwise disjoint, union original failures. Equivalent theory, pairwise/systematically unconnected for finite/countable enumeration. Pairwise unconnected iff systematic under Boolean consequence; no original independence needed for equivalence, systematic ensures nontrivial outputs. Order changes allocation/provenance; not finite algorithm for infinite list.4096 triples on4 worlds all exact. Task proof and ordering, no atomization guarantee. PE-20 §7.

### MF-20-11 — Source straight-conditional and displayed GAX defects [X,F]
D1 p17 visually confirmed straight A1,A1→A2,A2→A3 claimed pairwise unconnected, countervaluation010 falsifies first/third even complete independence;1695/4096 overlap,228/384 pairwise-independent,24/156 systematically independent. Still conjunction equivalent. D2 p18 printed GAX1 final consequent ZA (should IA), GAX2 IA (should ZA), final tautologies, lose missing axiom; N plus fixed point and finite cycle countermodels. Corrected formulas8 Boolean valuations verified. General cumulative algorithm correct; no assertion published edition same errors. Task preservation of original/corrected roles and independent qualification. PE-20 §7.

### MF-20-12 — Informational atoms, saturations and finite decomposition [D,P,F]
Atom=maximal proper extension, saturation=minimal nonempty expressible extension, negation duality. Atom connected iff other entails it; distinct atoms unconnected; saturation decides every expressible proposition; distinct saturations inconsistent. Full finite powerset atoms co-singletons, saturations singleton, unique atom decomposition by excluded worlds,4-world16 extension checks pass. Structural atom≠informational atom; four-element algebra both, larger algebra distinct atoms consistent and distinct saturations connected; degenerate cases separate. Task Boolean closure and source terminology, not graph-node decomposition. PE-20 §8.

### MF-20-13 — Infinite arithmetic atoms and non-atomization [S,P,C]
Full SOL 0,s with countable finitary syntax. Finite categorical function descriptions yield saturations, complements atoms; constant-zero structures size≥2 fail all axioms infinitely many, cycles/tails/N plus finite cycle violate exactly one, complements give common/unique atoms. G saturated by categoricity. No set of atoms entails G: zero-fixed models plus cycles indexed by subsets of primes have uncountably many sentence theories failing ZA; countably many saturation sentences cover at most countably many types, choose one satisfying no saturation and hence all atoms while violating G. Independent scoped proof, no full SOL compactness assumed, historical exact results pending. Task independently verify expressibility and cardinality proof. PE-20 §9.

### MF-20-14 — Semantic recovery and provenance boundary [D,C]
Logical recovery requires known P,C and exact profile; equivalent residual doesn't identify missing source, causal explanation, independent evidence or minimum remediation. Unknown P underdetermined from C; failure partition reallocates information by chosen order, not original support lineage. Representation loss may make recovery infeasible. Task typed recovery certificates, authority, candidate/supplement/witness roles, preserve original provenance. PE-20 §§2,5,7,10–12; MF-08/14/16/18.

### PE-20 proof queue and evidence ledger

Extend existing groups A–G: MF-20-01–05 Boolean recovery and overlap; 06–07 joint representation and expressive feasibility; 08–09 arithmetic profile; 10–11 transformations and confirmed defects; 12–13 atomization boundary; 14 provenance/admission. Q1–Q8 and D1/D2 in PE-20. Executed finite checks §11:81 pairs,1215 partition profiles,4096 axiom triples,288 successor functions,8 correction valuations,16 atom decompositions. Prior276 IDs preserved, not requalified. Targeted ScholarGPT metadata only; no broad literature review, code, CI or official OI changes.

**Historical stop (revision 15):** PE-01..20 extracted; Batch A12/12, Batch B8/20. All290 grouped MF entries pending final qualification. Next PE-21 U12 after owner continuation. S01–S12 ON HOLD.

## 23. PE-21 — Hypothesis roles, epistemic openness and discriminating observations

Source [PE-21](PE-21-U12-meanings-of-hypothesis.md), Corcoran, LaVine, Legault 2014, U12 one-page abstract. All PENDING. LS2/4/5/8/9 applied, complete text and visual review, hash prefix match; ScholarGPT W268054372 confirms title/Corcoran/year, other authors/pages from source heading, not independently collated. Historical claims source-reported, no complete formal theory in abstract.

### MF-21-01 — Holder/time-relative epistemic hypothesis [D,P,X]
Source H(a,t,φ) iff ¬K(a,t,φ)∧¬K(a,t,¬φ), known false not failure to know true. Factivity with bivalence excludes both knowledge claims, H invariant under negation with double-negation recognition. Does not require awareness, deliberate conjecture, belief or probability; explicit knowledge may not include logical truths, ideal model profile does. Holder/time status distinct from truth and theory independence. Task qualify knowledge/negation, awareness and epistemic evidence. PE-21 §2; MF-06/07/11.

### MF-21-02 — Hypothesis role versus epistemic status [D,X,C]
Antecedent, axiom, premise, temporary supposition, conjecture, explanation, prediction etc source context-dependent near-synonyms, not interchangeable types. Known true can be premise, known false reductio assumption, open proposition unassumed. Proposition, occurrence, role, adoption event, holder/time and evidence distinct. No infer truth from role or actual person ignorance from missing engine receipt. Task formalize typed relation and admission, not adopted schema. PE-21 §§1–2.

### MF-21-03 — Idealized epistemic cells and three-state classification [D,P,F]
Nonempty B⊆W containing actual w, Kp iff B⊆p, K¬p iff B∩p empty, H iff both truth-value intersections nonempty. Factive, mutually exclusive exhaustive; empty B invalid/inconsistent, not knowledge. Explicit support conflict separate; no higher-order introspection claim.240 profiles on4 worlds,65 known true/65 false/110 open,negation symmetry and direct oracle pass. Task align model family, consistency, factivity and explicit knowledge. PE-21 §3; MF-07/11/17.

### MF-21-04 — Refinement, resolution and reopening [P,X,F]
Nonempty B'⊆B including unchanged actual w preserves settled truth/falsity, H(B',p)⇒H(B,p); open resolves only actual-truth direction for fixed w. Expansion/revision may reopen, changed world/meaning invalidates simple persistence.1040 nested profiles:175 true stable,175 false stable,302 open persist,194 open→true,194 open→false,0 mismatch. Evidence update B∩E, settlement by eliminating one side; no claim actual evidence available. Task distinguish learning/revision, holder/context and coverage. PE-21 §3.

### MF-21-05 — Scoped assumption, conditional discharge and reductio [P,X,F]
B∩a⊆c iff B⊆(W\a)∪c, not global c or a; local consistency requires nonempty child; reductio B∩a empty iff B⊆¬a, check base consistent. Hypothetical world not actual knowledge, conditional proof does not promote C.4096 triples,2401 local entailments,1105 not global (671 vacuous/434 nonvacuous),1040 infeasible child with nonempty base. Task calculus, scoped proof/support and authority. PE-21 §4; MF-04/09/17.

### MF-21-06 — Exhaustive branch promotion [P,X,F]
If B⊆union_i a_i then all B∩a_i⊆c iff B⊆c; disjointness not necessary. Full powerset coverage necessary for uniform guarantee, choose c=union branches if missed world.65536 four-mask profiles,61440 nonempty base,34320 covered all pass,7825 uncovered both local pass/global fail. Complementary branch identity tested. Task coverage certificate, distinguish impossible branch and missing branch. PE-21 §4; MF-19.

### MF-21-07 — Prediction confirmation/refutation and auxiliary assumptions [P,X,F]
Open h in B, B∩h⊆q. Admitted nonempty B\q refutes h; observing q establishes h iff reverse entailment B∩q⊆h, else remains open. If prediction from h∧j, falsity only refutes joint unless j independently secured.736 profiles,302 positive settles/434 open,434 possible negative all refute/302 impossible negative. Not causal/probabilistic or statistical inference. Task qualified observation, support scope, background consistency. PE-21 §5; MF-18/20.

### MF-21-08 — Observation discrimination and resolvability [P,X,F]
Deterministic total o:B→Y, every nonempty outcome fiber settles p iff all opposite truth-world pairs have different outcomes; same as invariance of p on observational partition. One observed outcome may settle without global guarantee; noisy/nondeterministic case needs compatible-world sets and no shared possible outcome for opposite pairs.3600 partition/B/p profiles,1650 open of which880 globally settled by test/770 not,0 mismatch. Task proof, actual observation soundness, query coverage and no world change. PE-21 §6; MF-19-06/20-07.

### MF-21-09 — Guaranteed observation selection as hitting set [P,X,F,C]
Finite deterministic available tests o_j, D_uv={j:o_j(u)≠o_j(v)} for opposite truth worlds. J guarantees settlement iff hits every D_uv; feasible iff all D_uv nonempty, already settled empty family requires no test. Optimize cardinality or declared additive nonnegative cost, not expected utility or adaptive strategy.2048 event/test-subset profiles on8 worlds with three coordinate tests, minimum size histogram0:2,1:6,2:30,3:218; direct fibers vs pair coverage all agree. Task proof, actual observation library, joint outcome/cost feasibility, source coverage. PE-21 §6.

### PE-21 proof queue and evidence ledger

Extend existing groups A–G: MF-21-01–04 epistemic roles, cells, refinement; 05–06 scoped conditional and branch coverage; 07–09 refutation and discriminating observations. Q1–Q8 in PE-21, no literal mathematical error identified in abstract, historical verification deferred. Executed checks §8:240 state and1040 nested profiles,4096 local and65536 branch profiles,736 prediction profiles,3600 observation and2048 selection profiles. Prior290 identifiers preserved, not requalified. Targeted ScholarGPT metadata only; no broad literature review, code, CI or official OI changes.

**Historical stop (revision 16):** PE-01..21 extracted; Batch A12/12, Batch B9/20. All299 grouped MF entries pending final qualification. Next PE-22 U14 after owner continuation. S01–S12 ON HOLD.

## 24. PE-22 — Claimed consequence, nonsequitur, scope and grounded graph inference

Source [PE-22](PE-22-U14-meanings-of-non-sequitur.md), U14 single-author one-page abstract; full text/render examined. SHA-256 recorded; no prior U14 hash found in R4. ScholarGPT exact lookup unsuccessful; PhilArchive manuscript and related 2017 coauthored bibliography identified, not collated. LS2/4/5/8/9 applied. All PENDING.

### MF-22-01 — Claimed inference and narrow nonsequitur [D,X,C]
N(e) iff asserted deductive claim A(e,Γ,c) and Γ⊭_K c under exact profile. Distinguish invalid argument object from conclusion occurrence; absent claim differs from extraction unknown; false actual conclusion not necessary for invalidity. Literal discourse markers neither guaranteed necessary nor sufficient. Task define claim/scope/provenance admission and calibrate extraction. PE-22 §2; MF-01/02/14.

### MF-22-02 — Three-state claim and verification axes [D,F,C]
Separate claim ABSENT/UNRESOLVED/PRESENT and VALID/INVALID/UNRESOLVED semantic status; narrow defect requires admitted claim plus validated countermodel. 768 event/claim profiles (256 absent,256 unknown,81 present valid,175 present invalid), claim labels supplied, no parser test. Missing proof or timeout not invalidity; valid clears only encoded narrow claim. Task define authority and residual propagation. PE-22 §2.

### MF-22-03 — Informative conclusion and opening-statement qualification [P,X]
For nonempty K, ∅⊭c iff c nonvalid; {⊤} witnesses same if nonempty premises required. Any valid c follows from every Γ, hence universal opening-statement objection has tautology exception. Informative c can also be conclusion of valid {c} argument. Source meaning of informative conditional, dictionary claim unverified. Task qualify semantic/linguistic domain. PE-22 §3.

### MF-22-04 — Scope, countermodels and nonvacuous premise strengthening [P,X,F]
B=ModΓ,C=Mod c,D=B\C. Added R establishes entailment iff R∩D=∅; additionally B∩R∩C≠∅ for nonvacuity. Entailment monotone, satisfiability not. 4096 profiles,1105 invalid→valid,434 nonvacuous and671 vacuous. Additional assumptions do not establish original claim. Task verify scope and authority; no automatic premise insertion. PE-22 §4; MF-17/18/21.

### MF-22-05 — Bounded missing-assumption selection [P,X,F,C]
For finite candidate assumptions R_j, E_w={j:w∉R_j} for each bad world w. J establishes entailment iff hits all E_w; nonvacuity iff some good g satisfies every selected assumption. Search over g and restrict candidates to those true at g; no g means impossible. Distinguish from observation selection and information recovery. 4096 profiles,3217 valid,641 nonvacuous,175 repairable B,C pairs. Task verify admissible library, consistency, cost, provenance and solver witness. PE-22 §4.

### MF-22-06 — Idempotence, semantic gain and pragmatic relevance [P,X,F,C]
p⊨p∧p and converse. B∩C=B iff B⊆C, no model elimination; not zero communicative or proof value. 256 B,C profiles,81 zero gain,65 nonempty base→empty. Pragmatic appropriateness separate contextual predicate not determined by logical validity, graph distance or information gain. Task formalize explicit task-relative relevance, not universal relevance logic. PE-22 §5.

### MF-22-07 — Scoped ordinal sequence protocol [D,X,C]
Toy ordered-list transition i→i+1 under same scope; explicit start, nested scope, resumption and implicit markers required for wider use. A sequence violation is not logical invalidity. Candidate only, no parser or language-corpus test. Task specify grammar and permitted moves. PE-22 §5.

### MF-22-08 — Conjunctive inference hyperedge and projection error [D,P,X,F]
Rule U→v fires only when U⊆S. Nonempty-body binary projection fires when U∩S≠∅ and overapproximates closure, e.g. seed p and {p,q}→r. 512 profiles (3 nodes,6 potential rules,8 seed sets),72 strict projection overapproximations. Task verify typed hyperedge membership, scope and native adapter operation; no general graph entailment. PE-22 §6.

### MF-22-09 — Grounded least fixed point for finite positive Horn fragment [P,X,F]
F(S)=S∪{v: U→v admitted,U⊆S}, monotone/inflationary, ≤|V\S0| strict growth rounds. Limit equals intersection of closed supersets of S0; unsupported cycles cannot establish seedless facts absent admitted empty-body rule. All512 profiles agree with closed-superset oracle (same experiment as MF-22-08, not additional profiles). Task proof, trusted rule/seed admission, distinguish classical logic and nonmonotone TMS. PE-22 §6; MF-09.

### MF-22-10 — Profile-bound countermodel and proof admission [D,X,C]
Countermodel must satisfy every declared premise and falsify c under exact profile; invalidity is not timeout or missing proof. Validity needs checked proof or exhaustive justified model coverage. Claimed relation is not trusted proof rule; unknown extraction/profile remains residual. Task independently check encoding, evidence and authority, preserve occurrence/snapshot provenance. PE-22 §§2,6.

### PE-22 proof queue and evidence ledger

Extend existing groups A–G: MF-22-01–03 claim, occurrence and semantic status; 04–05 premise scope/strengthening; 06–07 semantic and pragmatic boundaries; 08–10 inference graph and admission. Q1–Q8 in PE-22. Finite checks §8: 768 claim,4096 library,4096 strengthening,512 Horn closure and256 information-gain profiles =9728 total; no production test. Prior299 grouped entries retained, not requalified. Targeted ScholarGPT and bibliography only; source-version discrepancy retained, no broad review, official OI changes, CI or code.

**Historical stop (revision 17):** PE-01..22 extracted; Batch A12/12, Batch B10/20. All309 grouped MF entries pending final qualification. Next PE-23 U20 after owner continuation. S01–S12 ON HOLD.

## 25. PE-23 — Disbelief, contrequence, aduction and signed contextual reasoning

Source [PE-23](PE-23-U20-disbelief-logic-complements-belief-logic.md), U20 Corcoran & Sanz 2008, one-page abstract; exact text/render examined, hash prefix matches. ScholarGPT W611922268 confirms authors/year/volume/issue; page436 confirmed by source and bibliographic record; additional indexed note not merged, external PDF not collated. LS2/4/5/8/9 applied. All PENDING.

### MF-23-01 — Doxastic polarity versus absence and assertion [D,X,C]
Bel(a,t,p) takes true, Dis takes false; ¬Bel(p) not Dis(p). Dis(p)=Bel(¬p) only under explicit negation recognition; attitudes not factive. Assertion/denial occurrence distinct from actual attitude, fact and proof admission. Task formalize holder/time, polarity, sincerity/authority and missing evidence boundaries. PE-23 §2; MF-07/11/21/22.

### MF-23-02 — Signed evidence states and conflict [D,X,C]
Independent positive/negative support bits give neither, positive-only, negative-only, both. Evidence statuses not four classical truth values or automatically a paraconsistent calculus. Failed search not negative support; context mismatch not same-context conflict. Empty compatible classical model class is invalid profile, not warrant for both signs. Task qualify conflict/abstention, scope and authority. PE-23 §§2,5; MF-09-17.

### MF-23-03 — Contrequence semantic dual and falsity preservation [D,P,F]
Γ⊨⁻c iff {¬p:p∈Γ}⊨¬c iff T(c)⊆⋃T(p). Countermodel all premises false and conclusion true. Requires contradictory negation and fixed K; arbitrary infinite union not necessarily finite disjunction. A4096 profiles: both consequence/contrequence1296, consequence-only1105, contrequence-only1105, neither590; direct and dual criteria agree. Task proof, semantic profile, countermodel admission. PE-23 §3.

### MF-23-04 — Singleton reversal and multi-premise boundary [P,X,F]
{p}⊨⁻c iff c⊨p in classical logic; finite Γ⊨⁻c iff c⊨∨Γ, not c⊨∧Γ or ordinary reversal of graph edges. {p,q}⊨⁻p∨q requires joint falsity. Aduction not abduction nor denying antecedent. B65536 profiles checked singleton equivalence and monotonicity. Task confirm exact logic and graph encoding. PE-23 §§3–4.

### MF-23-05 — Joint falsifiability and vacuity [P,X,F]
Γ jointly falsifiable iff ⋃T(p)≠K. Otherwise every contrequence vacuously valid, no factual warrant; empty Γ yields only K-contradictions. Of2401 valid profiles in A,1296 vacuous and1105 nonvacuous. Task qualify consistency/actual-world support and vacuous formal theorems separately. PE-23 §3.

### MF-23-06 — Structural laws and dual closure [P,F]
Cn⁻ extensive, monotone, idempotent via union inclusion; cut Γ⊨⁻r,Γ∪{r}⊨⁻c implies Γ⊨⁻c; generalized cut by union transitivity. Negation-transport modulo semantic double negation; no automatic syntactic identity, compactness or termination. B65536 profiles,28561 cut antecedents all satisfy cut. Same B as MF-23-04. Task qualify logic and closure domain. PE-23 §4.

### MF-23-07 — Mixed signed context semantics [D,P,X,F]
P=intersection of positive events,D=union of negative events,B=P\D. Nonempty B supports true iff subset c, false iff disjoint c, otherwise open; empty B inconsistent. C4096 profiles:1296 inconsistent,1105 true,1105 false,590 open. Actual truth only under sound intended-world membership; not doxastic omniscience. Task signed scope/provenance and consistency gate. PE-23 §5.

### MF-23-08 — Incompleteness of isolated polarity inference [P,X,F,C]
Mixed context can entail positive or negative results not derivable from corresponding isolated polarity: p∨q true,p false implies q true; p→q true,q false implies p false. False conjunction does not identify a false conjunct; false disjunction falsifies both. C434 mixed-positive gains and434 mixed-negative gains over isolated entailment, same experiment as MF-23-07. Task qualify mixed rules and support conjunction. PE-23 §5.

### MF-23-09 — Conditional proof-calculus transport [P,C]
Define aduction proof via R-deduction of negated premises to negated conclusion. Soundness and completeness transport if R sound/complete for declared entailment and supports negation; converse modulo involution with appropriate representation. Completeness alone not soundness, decidability or efficiency. Abstract's Sanz calculus not supplied/verified. Task retrieve exact rules in later qualification, prove scope and checker obligations. PE-23 §6.

### MF-23-10 — Categorical contradictory opposites and existential import [P,X,F]
Modern classical A/O,E/I exact complementary pairs, including empty S; nonempty S needed for A/E contrariety, I/O subcontrariety, A⇒I,E⇒O. D340 profiles n1..4,310 nonempty S,30 empty S; all contradictory pairs pass. Counterexample S={a,b},P={a}: A,E both false, contrary not contradictory. Not an attribution of modern semantics to Aristotle/Sanz. Task qualify language and existential import. PE-23 §6.

### MF-23-11 — Signed grounded rule transport [D,P,X,F,C]
Finite positive closure over signed literals, conjunctive rule bodies, authenticated seeds; least fixed point and no seedless unsupported cycles, empty-body rules exception. E512 profiles comparing iterative closure, closed-superset oracle and negative-labeled closure all agree;32 seedless grounded via admitted empty rule. Does not verify rule logical soundness or completeness; no negation-as-failure/retraction. Task qualify signed hyperedges, TMS integration and evidence admission. PE-23 §7; MF-22-08/09.

### MF-23-12 — Polarity-specific proof/countermodel authority [D,X,C]
Keep claimed positive/negative inference, relation, proof, verified countermodel, context, provenance and authorized support distinct. Contrequence countermodel has false premises/true conclusion, unlike consequence. Timeout or missing proof is neither sign; conflict cannot silently trigger classical explosion. Task define admission and independent checker, no inference from graph path alone. PE-23 §§2–3,7.

### PE-23 proof queue and evidence ledger

Extend existing groups A–G: MF-23-01–02 polarity/support; 03–06 dual consequence and closure; 07–08 mixed context; 09–10 calculus/categorical profile; 11–12 signed graph and authority. Q1–Q8 in PE-23, no literal mathematical error identified under declared semantics; source's specific completeness claim unresolved. Executed finite checks §9:4096+65536+4096+340+512=74580 profiles across five experiments, no production test. Prior309 IDs preserved, not requalified. Targeted ScholarGPT and bibliography only; no broad literature review, code, CI or official OI changes.

**Historical stop (revision 18):** PE-01..23 extracted; Batch A12/12, Batch B11/20. All321 grouped MF entries pending final qualification. Next PE-24 U18 after owner continuation. S01–S12 ON HOLD.

## 26. PE-24 — Cognition, evidentiality, metaknowledge and support provenance

Source [PE-24](PE-24-U18-an-essay-on-knowledge-and-belief.md), U18 Corcoran 2006, 13-page preprint, full extracted text read and all-page layout contact sheet inspected, exact hash prefix matches. ScholarGPT W187376857 and PhilArchive confirm bibliography; journal edition not collated, U19 overlaps not independent. LS2/4/5/8/9 applied. All PENDING.

### MF-24-01 — Cognition, factivity and process obligations [D,X,C]
Strict K implies truth and broad belief; successful source cognition requires understanding, evidence, marshalling, accurate grounded judgment. Four flags alone not sufficient; avoid circular certification. Ordinary justification not automatically factive; probable knowledge not automatically strict. Task independently specify stage semantics, premise and encoding authority. PE-24 §2, source pp1–5.

### MF-24-02 — Three knowledge types and capability authority [D,X,C]
KnowOf(object), Capability(operation/profile), VerifiedClaim(proposition/context/evidence) distinct. Knowing of proposition not knowing truth; knowing of skill not possessing skill. Registry not execution. Machine analogue only, no anthropomorphic cognition assertion. Task typed prerequisites, actual operation and validation receipts. PE-24 §2, source pp2,10–11.

### MF-24-03 — Certitude, evidentiality and partial-order boundary [D,P,X,F,C]
Source [0,1] evidentiality analogy not probability; credence here groundless belief. Product order on evidence/confidence axes retains incomparability; no order-preserving AND reflecting scalar into total order when incomparable. E81 pairs:9 equal,54 distinct comparable,18 incomparable. Confidence calibration operational proxy not direct certainty; policy threshold independently specified. Task validate axes and decision rules, no unqualified numerical scoring. PE-24 §3.

### MF-24-04 — False premise with true valid consequence [P,X,F]
p⊨p∨q; actual false p and true q yield true conclusion without sound premises. p⊭q generally (pen/car example requires link). Indefinitely many syntactic consequences possible; semantically distinct consequences require rich language, finite K≤2^|K| truth sets. B1024 profiles,256 false p/true q,148 of those p⊭q. Task check validity, premise truth, evidence and expressive scope separately. PE-24 §4.

### MF-24-05 — Mathematical example domain and construction [P,X]
Positive integers a²=2b² impossible by parity/descent; zero and reals outside claim. Diagonal triangles of square can be rearranged along hypotenuse to equal-area smaller squares, not arbitrary unaltered union; unequal squares with sides3s/5,4s/5. Task distinguish source wording, exact domain, construction and historical attribution. PE-24 §4.

### MF-24-06 — Attainability versus current evidence [D,P,X,C]
A strict settlement attainable, B at least warranted attainable; if A⇒B, A/¬A∧B/¬B partition meta-status. Source cognitivism/probabilism/skepticism proposition-relative; failed search not proof unattainable or globally unknown. Task qualify bounds, epistemic access, policy and coverage. PE-24 §5; MF-21.

### MF-24-07 — Factivity without positive introspection [P,X,F]
Reflexive R yields Kp⇒p; frame self-loops plus0→1→2, p true0,1, false2 yields Kp not KKp at0. Transitivity suffices for Kp⇒KKp; infinite iterations not logical contradiction. A1536 profiles,48 introspection failures,696 transitive profiles all pass. Operational fresh-certificate regress distinct. Task qualify frame and bounded meta-verification. PE-24 §6; MF-07/11.

### MF-24-08 — Existential knowledge without fixed known witness [P,X,F]
Open p in fixed cell B: every world has one true unknown member of {p,¬p}; existential property invariant on B, no fixed member known true. C96 profiles,42 open all satisfy. Typed meta-quantification and proposition identity required; no unrestricted truth predicate. Task scope K∃ vs ∃K and domain. PE-24 §6; MF-05/19/21.

### MF-24-09 — Acquisition modes and provenance [D,X,C]
Source result vs groundless credence, inference vs induction (includes mathematical intuition and testimony as experience), not standard statistical induction. Deductive final event may rely on testimonial/experiential inputs. Provenance DAG typed acquisition and verification events; reported proof not personally checked proof. Task qualify provenance and trust boundary. PE-24 §7.

### MF-24-10 — Origin multiplicity versus independent support [P,X,F,C]
Distinct origins≤occurrences; duplicate copies do not establish independent support; distinct labels not statistical independence. F1296 profiles of origin assignments and retained subsets,495 duplicate-origin,525 nonempty single-origin. Task verify lineage and dependency before aggregation. PE-24 §7; MF-14-10.

### MF-24-11 — Nonvacuous sufficiency and finite minimal supports [D,P,X,F]
B_S=intersection retained evidence events; V(S) iff nonempty B_S⊆C. V monotone under consistent additions only. Finite I, consistent S: V(S) iff some inclusion-minimal V-support M⊆S. Proof finite descent and inclusion. D524288 profiles:112912 inconsistent,119265 sufficient,292111 consistent insufficient;14540 sufficient with alternate minimal supports. Task independent proof, consistency, complete inventory and model semantics. PE-24 §8.

### MF-24-12 — Retraction and support survival [P,X,F,C]
For consistent S and S'⊆S, V(S') iff some original inventory minimal support survives; requires fixed K,C,events and complete support enumeration; revoked authority invalidates dependent support. D70409 sufficient profiles allow single occurrence removal, same experiment as MF-24-11. Inclusion-minimal not optimal/causal/independent. Task incremental truth maintenance and checker; no general nonmonotone guarantee. PE-24 §8; MF-08/09/21/22/23.

### MF-24-13 — Dated judgment and assertion identity [D,X,C]
Belief tokens holder/event-specific, content can repeat, statement separate event before/after judgment; unique identity not just time/content. Source deliberate-statement sincerity account separates actual truth and belief; intent cannot be inferred from output error. Task typed versioned claim, judgment and speech act, source authority and scope. PE-24 §9; MF-14/22/23.

### MF-24-14 — Evidence-controlled revision and nonarbitrary admission [D,X,C]
Source philosophical thesis judgment voluntary not arbitrary; evidence seeking/defeaters change beliefs. Engineering proposal statuses change through authorized evidence events, not arbitrary fact toggles; assumptions remain labeled; withdrawal not proof opposite, conflict not unique correction. Task bounded policies, residual and provenance, no empirical psychology assertion. PE-24 §9; MF-08/09/23.

### PE-24 proof queue and evidence ledger

Extend existing groups A–G: MF-24-01–03 cognition/axes;04–06 soundness/domain/attainability;07–08 metaknowledge;09–10 provenance;11–12 support/retraction;13–14 judgment and revision. Q1–Q10 in PE-24; qualified pen/car example, indefinite distinct consequences, geometric wording, measurement and regress claims. Executed finite checks §11:1536+1024+96+524288+81+1296=528321 profiles; prior321 IDs preserved, not requalified. Targeted ScholarGPT and confidence-calibration metadata only; no broad literature review, code, CI or official OI changes.

**Historical stop (revision 19):** PE-01..24 extracted; Batch A12/12, Batch B12/20. All335 grouped MF entries pending final qualification. Next PE-25 U19 after owner continuation. S01–S12 ON HOLD.

## 27. PE-25 — Holder-relative knowledge and opinion, episodes, expertise and graded metaknowledge

Source [PE-25](PE-25-U19-investigating-knowledge-and-opinion.md), U19 Corcoran & Hamid 2014, 48-page preprint, complete extracted text examined and layout contact sheets inspected, exact hash prefix matches. ScholarGPT W1497294290 and DOI 10.1007/978-3-319-10193-4_5 identify published chapter pp95–126; no typeset collation. Source p43 explicitly reworks PE-24, not independent corroboration. LS2/4/5/8/9 applied. All PENDING. Distinguish new refinements from repeated earlier results.

### MF-25-01 — Holder/time/criterion-relative knowledge and opinion partition [D,P,F,C]
For fixed a,t,k, K⊆B∩T; O=B\\K, disjoint and exhaustive relative to broad B, not all propositions. Stronger h with K_h⊆K_k gives O_k⊆O_h; K_k\\K_h changes classification by criterion not truth. A288 profiles two holders/truth/ordinal ranks/threshold, all local partition/factivity/nesting pass. Toy grades not measured. Task qualify nested standards and operational evidence vs factivity. PE-25 §3, source pp3–5,8–11,22–23.

### MF-25-02 — Cross-holder aggregate overlap and factive consistency [P,X,F]
Union K* and O* may overlap despite local disjointness; K*⊆T, cross-holder opposite factive knowledge impossible for same fully bound content, contrary opinions possible. A40 cross-holder overlap,90 some K,140 false opinions; same A as MF-25-01. Missing record not global negative. Task define aggregation scope and authority. PE-25 §3; MF-21/23/24.

### MF-25-03 — Factive probable knowledge and credence partition qualification [D,X,C]
U19 explicitly all knowledge senses factive, probable knowledge not probably knowledge or probability. p8 groundless TRUE credence conflicts with universal result/credence partition p30 for false groundless beliefs; pp15–16 exclusion of all knowledge does not imply groundlessness for false grounded opinions. Candidate C0 groundless broad B, Ctrue=C0∩T; Result=B\\C0 if exhaustive grounding dichotomy; O=B\\K. Preserve source ambiguity, not adopted terminology. Task disambiguate profile. PE-25 §§2–3; MF-24-03/09.

### MF-25-04 — Acquisition episode and current admission projection [D,P,X,F,C]
Immutable dated judgment event and active applicability separate; historical K token not sufficient for current K (note9), later judgment same content new token (p35); current O=B\\K not union of lower-grade events. E512 profiles 3 tokens,2 holders,2 grades,8 active subsets;224 historical K holder loses current K,296 some active K,84 lower-grade active token coexists with holder's K token. Toy admission rule existential; historical event correction append supersession, fixed truth/context. Task scope and time, revocation, actual support. PE-25 §4; MF-24-12/13/14.

### MF-25-05 — Expertise as bounded competence and limitation knowledge [D,X,C]
Fourth kind expertise involves experience, three other knowledge kinds, open questions and limitations; compatible with false beliefs. Not truth grade. Candidate operation/profile/snapshot capability certificate with coverage and residual, registry not proof of execution or totality; note10 value distinct from epistemic grade. Task bounded operational conformance. PE-25 §4; MF-24-02.

### MF-25-06 — Time-indexed evidentiality and signed certitude [D,X,C]
U19 pp12,18–19 explicit temporal trajectories and signed assurance/doubt axis, conceptual independence not statistical; e may rise while c falls, memory decay may lower e, false p may receive high confidence. Product-order result MF-24-03 remains pending, no numeric calibration or independent rerun. Task distinguish confidence, evidence, doubt/disbelief, time-bound proposition and policy. PE-25 §5.

### MF-25-07 — Objective/subjective senses and symmetry-relative classification [D,P,X,F,C]
Holder-dependent achievement compatible with objective grounding; distinguish contrasting bias sense. Note19 object vs concept/term logicality. For group G acting on W, S invariant iff union of orbits; complement equivariance for bijections not invariance. F384 subset/permutation pairs,120 fixed,264 nonfixed; full symmetric group only ∅,W fixed by all. Not Tarski's complete criterion or universal objectivity; declare semantic transformations. Task verify profile and typed relabeling. PE-25 §5.

### MF-25-08 — Compositional interpretation and lossy representation [P,X,F,C]
Ordered operands alone cannot distinguish binary connectives. C1024 truth-function pair/input profiles,512 differing outputs,448 coinciding outputs across distinct functions; observed agreement not semantic identity. Preserve operator, arity, scope, binding and profile, comprehension vs decision/metacomprehension distinct. Task qualify semantic encodings; not proof AST sufficient. PE-25 §6; MF-13/14/22.

### MF-25-09 — Cross-grade factive metaknowledge [P,X,F]
Nested reflexive accessibility R_s⊇R_w: K_s p⇒K_w p and K_s K_w p⇒K_s p by inner factivity, not positive introspection. Nonfactive inner operator counterexample. B17496 profiles,2187 weak-only,3564 strict-knows-weak,2025 weak-knows-weak without strict p; no violations. Source personal process distinct from normal modal semantics (note26); no resolution of unrestricted regress. Task qualify grade logic and meta-audit. PE-25 §6; MF-24-07.

### MF-25-10 — Aggregate knowledge, truth and consensus limits [P,X,F,C]
K*⊆T; malformed p32 subset wording retained/qualified, strictness needs unknown truth, proper subset not necessarily smaller cardinality. Consensus among nonempty agent set not truth, D54 profiles two unanimous positive incl false, two unanimous negative incl true. One factive knower sufficient independently of consensus. Unknown truth and typed T-schema repeated MF-24-08/MF-05; no global negative from missing record. Task explicit scope, factivity, reliability and provenance. PE-25 §7.

### MF-25-11 — Corrected false-premise example and justification transmission [P,X,C]
U19 p21 repairs U18 pen/car to new pen⇒pen (exact text compared); false premise/true conclusion valid unsound example. Universal JTB objection needs justification transmitted along inference and absence of independent grounding; arbitrary nonfactive justification predicate alone insufficient. Previous MF-24-04 remains historical and pending. Cognitive justification factivity by definition not checker. Task qualify justification profile, source corrections and proof/premise validity. PE-25 §§2,8.

### MF-25-12 — Acquisition route and assertion provenance [D,X,C]
Same content can be intuition or inference at different episodes; derivability not historical derivation; source broad deduction admits fallacy. Primary assertion and indirect attitude claim distinct, latter contextual; no deception inference from erroneous output. Repeated PE-24-09/13 refinements, not independent evidence. Task actual provenance and typed speech acts. PE-25 §8; MF-22/23/24.

### MF-25-13 — Scoped evidence revision and source-domain qualifications [D,X,C]
Loss of support not adoption of opposite, conflict need not undermine all unrelated propositions. Scope examples nonnegative single-digit squares {0,1,4,9}, positive three; Fermat positive integers/common integer exponent>2; temperature conversion p35 and unique even prime p38 checked, geometric rearrangement and indefinite consequences retained MF-24-04/05. Source attitudes/choice and historical claims not empirical laws; no current open-conjecture verification. Task explicit domains, time/authority and residuals. PE-25 §§6,8–9.

### PE-25 proof queue and evidence ledger

Extend existing groups A–G: MF-25-01–03 holder/threshold/factivity;04–06 episodes/competence/axes;07–08 symmetry/composition;09–10 meta and aggregate;11–13 correction/provenance/scope. Q1–Q10 in PE-25; explicit source overlap with U18, repaired example, credence-scope tension and malformed p32 sentence. Executed checks §10:288+17496+1024+54+512+384=19758 profiles. Prior335 IDs preserved, not requalified; no double counting earlier experiments. Targeted ScholarGPT bibliography only; no broad review, production code, CI or official OI changes.

**Historical stop (revision 20):** PE-01..25 extracted; Batch A12/12, Batch B13/20. All348 grouped MF entries pending final qualification. Next PE-26 U17 after owner continuation. S01–S12 ON HOLD.

## 28. PE-26 — Speech acts, reporting coverage, quotation and semantic dependency

Source [PE-26](PE-26-U17-lies-half-truths-and-falsehoods.md), U17 Corcoran & Miller 2012, one-page abstract; full text/render examined, hash prefix matches. ScholarGPT exact retrieval unsuccessful, public bibliographies corroborate; targeted Tarski §1 indexed translation text pp158–162,164–165 examined, external PDF screenshot failed, no 1983 visual collation. LS2/4/5/8/9 applied. All PENDING.

### MF-26-01 — Assertion, truth and nonbelief as independent dimensions [D,X,F,C]
Source rough lying account is act of stating nonbelieved content, not content falsity. Disbelief vs open vs unknown attitude distinct; truth-valueless lies raise proposition-domain question. A24 stipulated profiles:12 nonassertion,3 sincere,6 nonbelief assertions (2 each true,false,undefined),3 unresolved. No inference of AI intent or universal definition. Task qualify content/scope/authority and missing information. PE-26 §2.

### MF-26-02 — Habit and pragmatic misleadingness boundaries [D,X,C]
One false output or occasional nonbelief assertion cannot establish habitual lying; no threshold supplied. Half-truth source categories involve intention or omission of supposed problems; neither inferable solely from truth status. Task classify support, scope, coverage, uncertainty disclosure; do not anthropomorphize. PE-26 §§2–3; MF-24-13/25-12.

### MF-26-03 — Partial disclosure and compatible-model loss [D,P,X,F,C]
P=B∩A, F=P∩E, nonempty F⊆P, omitted E follows from partial iff F=P. F⊆Q and P⊄Q distinguishes full vs partial entailment, not intent or falsity. B4096 profiles:2401 empty F,1105 nonempty equal,590 nonempty strict loss. Require explicit materiality/coverage/actual-world membership. Task qualify reporting obligations and evidence scope. PE-26 §3.

### MF-26-04 — Self-referential negative truth equation [P,X,C]
Self-naming and valid disquotation/substitutivity yield x=¬x, no Boolean assignment. Does not follow from syntax loop alone; domain, denotation, predicate and logic prerequisites. Tarski p158 textual evidence; source natural-English challenge not grammar proof. Task qualify language and truth scope, no global truth predicate. PE-26 §4; MF-05.

### MF-26-05 — Fixed quotation name versus variable name constructor [D,X,C]
Quotation literal not substitutable internally by ordinary variable substitution; typed name constructor, binding, identity and denotation distinct. Tarski pp159–161 discusses ambiguity, so no-discussion criticism requires narrowing. Task capture avoidance and syntactic/semantic layers. PE-26 §5; MF-03/07-09/14/15.

### MF-26-06 — Quotation coherence and second antinomy [P,X,F]
q:S→N, v:S→{0,1}, q(i)=q(j)⇒v(i)=v(j); for c∈S self-fiber equation v(c)=∀i(q(i)=q(c)⇒¬v(i)) implies v(c)=¬v(c). E648 profiles:378 coherent,99 equation solutions all incoherent,0 coherent solutions. Finite reconstruction not full substitutional calculus. Task verify domain/self-naming/coherence and countermodels. PE-26 §5.

### MF-26-07 — Strict semantic-dependency stratification [P,X,F,C]
Finite graph rank l(i)>l(j) on i→j iff acyclic; longest-path construction, cycles contradict rank. D512 graphs on3 nodes including loops:25 acyclic,487 cyclic; rank existence agrees with reachability. Only typed strict semantic dependencies, not all graph relations. Task determine edge meaning and admissible hierarchy. PE-26 §6.

### MF-26-08 — Conditional uniqueness of ranked evaluation [P,X,C]
Finite DAG with total deterministic local functions and fixed base values has unique bottom-up evaluation. Undefined inputs/inconsistent base or incorrect encoding not repaired by acyclicity. Rank policy analogy, not material adequacy or Tarski undefinability proof. Task verify function totality and truth-language scope. PE-26 §6.

### MF-26-09 — Signed functional cycle parity and fixed-point count [P,X,F]
Boolean x_i=b_i or x_i=x_j XOR s_i, one outgoing dependency max. Odd cycle implies no solution, otherwise 2^k for k even cycles; attached trees determined. C512 systems:219 zero,128 unique,140 two,24 four,1 eight;128 acyclic all unique. General Boolean SCCs not covered (x=x∧0 unique). Task independent proof and actual graph semantics/solver qualification. PE-26 §7.

### MF-26-10 — Fixed point versus grounded support and partiality [D,X,C]
Positive cycles can have multiple assignments, not proof of grounded support; no fixed point differs from solver unknown. Strong Kleene negation U=¬U local fixed point not full liar solution, U not epistemic missing evidence. Separate dependency topology, semantic equations, admissible proof, truth/evidence/status and residuals. Task profile-specific SCC investigation, no global nonclassical logic. PE-26 §7; MF-22-09/23-11.

### PE-26 proof queue and evidence ledger

Extend existing groups A–G: MF-26-01–03 acts and coverage;04–06 truth/name/scope;07–10 stratification and fixed points. Q1–Q7 in PE-26. Executed checks §9:24+4096+512+512+648=5792 profiles. Prior348 IDs retained, not requalified. Targeted ScholarGPT and public textual verification only; exact external Tarski PDF screenshot unavailable, no broad review, production code, CI or official OI changes.

**Historical stop (revision 21):** PE-01..26 extracted; Batch A12/12, Batch B14/20. All358 grouped MF entries pending final qualification. Next PE-27 U26 after owner continuation. S01–S12 ON HOLD.

## 29. PE-27 — Imprecise belief representation, accuracy dominance and credal decision rules

Source [PE-27](PE-27-U26-imprecision-and-representation-of-belief.md), U26 Molinari draft 2022-09-18,24pp, exact hash matches; all text and layouts examined, critical equations high-resolution inspected. ScholarGPT Google Scholar exact-title author-hosted draft; OpenAlex no match in first10/95, no journal/DOI established, external bytes not collated. LS2/4/5/8/9. All PENDING. Distinguish draft claims, corrections and our examples.

### MF-27-01 — Finite world/domain and extension obligations [D,X,C]
Ω nonempty finite, F complement-closed not necessarily algebra; b(A)=0 not disbelief. Eq3–5 require union scope; Eq9 singleton masses require full world probability. Precise p on partial F need not uniquely extend; four-world equal pair masses counterexample. Task declare model coverage, event identity and full joint constraints. PE-27 §2.

### MF-27-02 — Preface joint uncertainty and logical consistency [P,X,C]
101 claims, error-count probabilities .01 zero,.97 one,.02 two, uniformly assigned within count, each p(A)=.99 and p(any error)=.99 exact. Full-support selected model, high threshold acceptance may be logically inconsistent yet WADA. Not logical truth, not independence. Task distinguish logical admission and probabilistic acceptance. PE-27 §2; MF-10-06/11-23.

### MF-27-03 — Additive belief score and precise threshold [D,P,C]
X_b=Σb(A)[(R+L)1_A−L],0<R<L; r=L/(R+L); independent coordinate optimum accept if p>r, reject if p<r, tie either. Requires unrestricted binary vectors and fixed distinct propositions/rewards; contradiction pair contributes R−L, tautology/∅ forced in WADA. No normative threshold adopted. Task score and candidate-menu qualification. PE-27 §2.

### MF-27-04 — WADA/SADA and precise witness support [P,X,F,C]
Precise MEU⇒SADA; full support⇒WADA, not zero-mass case. LP p∈Δ, event inequalities by b, max t with p_w≥t. A256 profiles:10 WADA,16 SADA,16 feasible,10 positive full-support,6 precise not WADA. LP numerical tolerance1e-8, exact certification pending. Task keep logical coherence distinct and solver certificates. PE-27 §3.

### MF-27-05 — Strongly coherent belief without precise witness [P,X,F]
Four worlds, F masks0,15,1,14,3,12,5,10,6,9, R3,L4, Ω-only score3 constant. p1≥3/7 from rejected triple; sum of three rejected containing1 pairs gives p1≤5/14 contradiction. Exact WADA via remove complement pairs, m≤4 additions, incidence bounds; C1024 vectors checked. No claim novelty. Task verify proof and domain, cite related Easwaran result in qualification. PE-27 §3.

### MF-27-06 — Coherent lower/upper previsions and homogeneity [D,P,X,C]
l=min_{p∈C}E_p, u=max=−l(−X), finite nonempty compact convex C; lower superadditive, upper subadditive, positive homogeneous for λ≥0 only. Eq14 missing scalar restriction; vacuous l(A)=0,l(−A)=−1 counterexample negative λ. Convex closure retains linear extrema; attainment needs compactness. Task qualify lower-envelope theorem/domain. PE-27 §4.

### MF-27-07 — Vacuity and boundary events [P,X,C]
C=Δ gives l=min,u=max; proper nonempty A [0,1], ∅[0,0],Ω[1,1]. Footnote21 universal endpoints/every b false without scope; complement-pair b with Ω/∅ correct satisfies local yet dominated. Ignorance not infeasible evidence; no factivity. Task explicit normalization. PE-27 §4.

### MF-27-08 — Maximality representation equivalence [P,C]
Source rule WADA plus u(X_b−X_b')≥0 all b'; no competitor with l(gain)>0. For vacuous, WADA implies each difference identical0 or positive somewhere, hence represents exactly WADA; Proposition1 immediate. ∀competitor∃p distinct from ∃p∀competitor. Nonempty finite menu admits undominated expected maximizer for some p in nonempty C. Witness not actual evidence. Task qualify global rule and quantifiers. PE-27 §5.

### MF-27-09 — Imprecise Lockean necessary thresholds [P,X,C]
l(A)>r forces belief, u(A)<r forces nonbelief by single-coordinate strict lower gain. Crossing/tie imposes no local condition, not both choices globally realizable. A.4 p24 first uses lower instead of upper in condition(ii), final contradiction correctly upper. Task corrected proof, alternatives and scope. PE-27 §5.

### MF-27-10 — Fixed-credal global counterexample and NEN scope [P,X,F,C]
Ω3 R2,L3 b all pairs+Ω score(3,3,3), WADA via uniform; C=conv{(0,0,1),(0,.6,.4)}. b passes local but {2,3},Ω score(−1,4,4) expected4 throughout, strictly defeats. B59136 profiles (231 one/two-vertex hulls×256),1191 maximal,75 WADA/local not maximal; all maximal pass local, interval and WADA. NEN* p18 existential equivalence not fixed-evidence equivalence. Task retain joint model/global test. PE-27 §5.

### MF-27-11 — Natural extension sign defect and LP correction [P,X,C]
Printed Eq18 X−α≥Σλ(l(X_j)−X_j) reversed: proper A,A^c vacuous l=0, X=0, equal λ=t gives α=t unbounded, violates l(0)=0. Correct primal min E_pX over p∈Δ,E_pX_j≥l(X_j); finite dual X−α≥Σλ(X_j−l(X_j)),λ≥0. Tightness needed for coherent extension, feasible nonempty. Task exact LP duality/certificates and independently verify original Walley formula. PE-27 §6.

### MF-27-12 — Minimal commitment and extension-dependent representation [P,C]
C_G all distributions satisfying coherent assessments; any compatible coherent extension credal class subset, l_nat≤l',u_nat≥u'. WADA independent, thus maximal set nat contains extension's set. Not universal preference, no automatic unique extension; infeasible not vacuous. Task scope/admission and explicit constraint set. PE-27 §6.

### MF-27-13 — Event marginals do not determine gamble bounds [P,X,F,C]
Two convex hulls of permutations (1,3,6)/10: C vertices(1,3,6),(6,1,3),(3,6,1); D other three. All8 event intervals agree, gamble(0,1,2) bounds C[.7,1.5],D[.5,1.3]. D8 exact comparisons. Need joint model, not independent node intervals. Task qualify correlation/constraint representation. PE-27 §6; MF-11-15.

### MF-27-14 — Alternative decision rules and quantifier distinctions [D,P,X,C]
E-admissibility ∃p∀competitor, same existential representable class as precise. Γ-maximin implies condition(ii) by lower superadditivity but may fail WADA; interval domination u(X)≥max l(Y) weaker than maximality, Ω2 source example dominated. p23 fixed-P nonmaximality not implication of non-WADA; specific example independently dominated. B2796 interval dominated. Task decision rule, menu and authority. PE-27 §7.

### MF-27-15 — Γ-maximin dominated belief in source score menu [P,X,F]
Resolves draft A.2.2 open question within declared model: Ω3 R2,L3 b={3},{2,3},Ω score(−4,1,6); b'={1,3},{2,3},Ω (1,1,6) dominates. p=(0,.4,.6) MEU max4, q=(.2,0,.8) gives4 and5. C=conv{p,q} both minima4, no higher lower since p upper bound4. Thus dominated Γ-maximin choice even genuinely imprecise. B36 dominated maximin profiles, same experiment as MF-27-10. Task independently verify exact witness, not novelty claim. PE-27 §7.

### MF-27-16 — Prior predictive equivalence and hidden evidence [P,X,C]
Urn predictive1/2 alone insufficient for update1/6; Beta(1,1) latent θ with conditional iid draws → Beta(1,5) after four black →1/6. Known θ=.5 keeps .5. Revealed composition changes uncertainty despite equal predictive point under first model. Task specify prior/likelihood, conditional evidence, no automatic confidence policy. PE-27 §8.

### MF-27-17 — Strict comparative evidence and epistemic interpretation [D,P,X,C]
Open p(T)>1/2 yields inf E(T−H)=0, closure loses strict boundary. Store strict relation separately; do not invent uniform margin. Witness/evidence/credence ontology and decision rule distinct; no metaphysical reduction or epistemic norm proved by representation. Task qualify strict constraints and provenance. PE-27 §8.

### PE-27 proof queue and evidence ledger

Extend existing groups A–G: MF-27-01–03 scope/score,04–05 precise witnesses,06–07 previsions,08–10 maximality/local-global,11–13 natural extension/dependence,14–15 decision criteria,16–17 evidence. Q1–Q10 in PE-27. Eq18 sign defect, Eq14 scope, A.4 polarity typo, vacuous endpoints, NEN fixed-vs-existential, urn prior and A.2.2 witness retained. Finite checks §10:256+59136+1024+8=60424 profiles; exact integer comparisons, numerical LP limited, overlapping menus, no production tests. Prior358 IDs preserved, not requalified. Targeted ScholarGPT and bibliography only; no broad review, code, CI or official OI changes.

**Historical stop (revision 22):** PE-01..27 extracted; Batch A12/12, Batch B15/20. All375 grouped MF entries pending final qualification. Next PE-28 U27 after owner continuation. S01–S12 ON HOLD.

## 30. PE-28 — Reason maintenance, founded support, conditional proof and dependency-directed backtracking

Source [PE-28](PE-28-U27-a-glimpse-of-truth-maintenance.md), U27 Doyle IJCAI1979 pp232–237, complete six-page supplied paper examined, hash prefix matches, all layout images and individual rules/examples pp234–237 inspected. ScholarGPT searches no exact paper record; official IJCAI/DBLP verify bibliography; no external byte collation. LS2/4/5/8/9. U28 fuller same-lineage source, not independent replication. All PENDING.

### MF-28-01 — Node labels versus truth and typed SL reasons [D,X,C]
Source IN/OUT reasons, not truth; p and ¬p distinct nodes, four label pairs; absence or incomplete computation not verified OUT. SL(h,P,N) enabled iff P⊆B,N∩B=∅; AND signed inputs, OR alternative justifications, empty premise always valid relative to rule inventory. Same projected adjacency can represent different AND/OR rule semantics. Task typed hyperedges, proof authority and source profile. PE-28 §2; MF-07-11/09-17/18/23-01.

### MF-28-02 — Assumption classification and alternate support [D,X,C]
Source assumption depends on selected well-founded nonmonotonic justification with nonempty outlist. Mere presence of default rule does not make every supported state an assumption; independent premise may sustain belief after default invalidation. Task preserve selected and alternative proof reasons, do not identify OUT with object negation. PE-28 §§2,6–7.

### MF-28-03 — Supported fixed point versus grounded signed closure [P,X,F,C]
Restricted SL-only model: discard rules blocked by candidate B, erase negative tests, require B=least positive closure. Grounded implies supported; supported a←a candidate {a} not founded. Ranked positive proof for each IN plus supported closure sufficient in this fragment; signed tests checked against candidate. A988 programs (3952 label evaluations),988 supported labels,567 grounded,421 unfounded supported. Modern reconstruction not Doyle's exact algorithm. Task independent semantics and proof checking. PE-28 §3; MF-09-04/11/22-09.

### MF-28-04 — Nonmonotone labeling multiplicity and convergence limits [P,X,F,C]
a←not a no grounded label; mutual defaults two, synchronous all-OUT start oscillates. A430 programs no grounded label,549 unique,9 two (same experiment as MF-28-03). Distinguish semantic conflict, no model, nonuniqueness, incomplete search; no automatic prohibition on graph cycles. Task bounded model selection/revision. PE-28 §3; MF-26-09/10.

### MF-28-05 — Affected positive frontier and founded retraction [P,X,F,C]
Fixed positive rules, removed roots R\\R', F all descendants incl self. Outside F labels invariant by derivation-round induction. Clear F, reseed with R' and unaffected grounded labels, recompute least closure equals global rebuild. B13824 profiles,5888 changed,4609 naive support-only deletion failures,5568 affected cones include unchanged label. Signed cases require both polarities and fixed boundary choice; no general nonmonotone theorem. Task actual signed dependency and rebuild checker. PE-28 §4; MF-09-06/14/23,24-12.

### MF-28-06 — Scoped conditional proof and residual dependencies [D,P,X,C]
Source SL unions and CP discharges hypotheses; A→B,B→C,A proof yields A→C residual premises1,2 after discharge3. Scoped occurrence identity, negative status hypotheses distinct from object negation, valid hypothetical proof not vacuous actual-state material implication. Preserve undischarged provenance and rule authority. Task qualify CP semantics from U28, no unrestricted compilation. PE-28 §5.

### MF-28-07 — Fixed and extensible defaults [D,P,X,F,C]
Fixed Fi←G,not all competitors; extensible Fi←G,not D_i and D_i←Fj for j≠i. Projected equivalence with independent alternative premises and no other denial reason. C32 profiles unique labels,22 multiple choices,1 no choice; explicit denial can leave2 profiles no choice. No exactly-one constraint, independent Fi support can survive, external alternative selection required. Task scope/exclusivity/unknown alternatives. PE-28 §6.

### MF-28-08 — External contradiction marking and maximal assumption frontier [D,P,X,C]
Source solver marks contradiction, TMS not autonomous truth checker. Selected founded DAG induces strict reachability order; maximal assumptions antichain, every assumption below/equal one maximal. Not minimal core/cost, depends on selected proof. A=not D,B=A with E OUT,D=B illustrates self-undermining lower-culprit repair. Task proof-specific order and designated conflict semantics. PE-28 §7.

### MF-28-09 — Conditional nogood and residual-context validity [D,P,X,C]
CP(c,S,∅) records exclusion of simultaneous assumptions under residual authority, not universally permanent classical negation; empty S conflict without selected retractable assumptions. Hit every verified active nogood under fixed profile (earlier MF-08-23/09-08), not arbitrary global consistency. Task validity under revision, alternative proof coverage and scoped provenance. PE-28 §7.

### MF-28-10 — Conditional blocker and repair survival [P,X,F,C]
Source Eq3 D1←NG,S\\{A_i},not D2..Dk disables one default justification. E32 condition profiles,2 active blockers,1 conflict survives via independent A premise. Neither proof of object ¬A_i nor guaranteed node withdrawal; can reactivate when context changes. Task recheck all supports and conflict; escalation if no assumptions. PE-28 §7.

### MF-28-11 — Scheduling replay and nonchronological retention [P,F,C]
Source pp236–237 replay on8 nodes 5 stages, all256 candidate labels each, unique IN sets {1,3},{1,3,5},{1,4,6},{1,4,6,7},{2,3,6,8}. N6 CP reduced to premise under fixed proof, N8 residual N6; N2 time≠1000, no concrete replacement time. Retain learned reasons, invalidate if authority changes. Not actual CP/backtracking implementation. Task replay independent checker and general proof scope. PE-28 §8.

### MF-28-12 — Bounded revision and completion boundaries [D,X,C]
Source stops when contradiction OUT or no assumptions; repeated backtracking may encounter other support. No general termination, consistency restoration, completeness, optimality or performance proof. Need declared resource/state/novelty limits, distinguish repaired, unresolved, inconsistent base, unavailable checker. Source efficiency claim not tested. Task qualification of actual maintenance/control algorithm, no adoption. PE-28 §§7,9.

### PE-28 proof queue and evidence ledger

Extend existing groups A–G: MF-28-01–02 labels/reasons;03–04 foundedness and signed model;05 retraction;06 CP;07 defaults;08–10 conflicts/frontier/repair;11–12 replay and bounded control. Q1–Q9 in PE-28. Executed checks §10:988+13824+32+5+32=14881 outer profiles, inner enumerations separate; shared finite checker, no production tests. Prior375 IDs preserved, not requalified. Targeted ScholarGPT and public conference bibliography only; no broad review, code, CI or official OI changes.

**Historical stop (revision 23):** PE-01..28 extracted; Batch A12/12, Batch B16/20. All387 grouped MF entries pending final qualification. Next PE-29 U28 after owner continuation. S01–S12 ON HOLD.

## 31. PE-29 — Detailed reason maintenance, selected support, FIS and control

Source [PE-29](PE-29-U28-a-truth-maintenance-system.md), U28 Doyle MIT AIM-521 June1979,45pp scan; hash matches; all rendered layouts and single batch OCR reviewed with selected critical visual checks. ScholarGPT no exact memo record; MIT archive confirms identity, no external edition collation. Same lineage as PE-28. LS2/4/5/8/9. All PENDING.

### MF-29-01 — External semantic reason versus internal maintenance form [D,P,X,C]
Source p10 stores external inference explanation without inspecting it; internal SL/CP checks statuses not truth. Need independently authorized checker/receipt, actual rule and provenance. Selected assumption definition p11 vs loose p6; existence of default differs from selected support. PE-29 §2; MF-28-01/02.

### MF-29-02 — OUT failure-witness certificate under fixed inventory [D,P,X,C]
For disabled SL choose one failing literal per rule, unchanged witness labels imply every rule remains disabled; requires complete fixed inventory, refresh on insertion or changed witness, not global foundedness. A24192 profiles,12160 both disabled,4256 unchanged watch,2736 distinct safe states. PE-29 §2.

### MF-29-03 — Dependency relation hierarchy and selected-watch cycles [D,P,X,C]
All mentions ⊇ supporting nodes ⊇ antecedents (IN only); inverse/closure preserve inclusion. Foundations vs ancestors, consequences vs affected/believed consequences, repercussions distinct. Fig1 D64 assignments,2 supported,1 grounded {2,4,5}; ancestor(1) self-cycle despite OUT/no foundations. Task maintain typed indexes and proof authority. PE-29 §2.

### MF-29-04 — Partial SL validity and transient NIL [D,P,X,C]
For disjoint signed body and partial label, valid iff all completions enable, invalid iff none, deferred otherwise. F729 profiles:125 valid,386 invalid,218 deferred. Unconstrained completions only; NIL not truth value or verified OUT; source Step5 temporary relaxation. PE-29 §3.

### MF-29-05 — Revision event and fast-path notification obligations [D,P,X,C]
§3.2 seven steps, oldest-first, p16 early stop omits explicit Steps6/7, retraction not detailed; p36 proposes argument-change signaling. Same label may hide new receipt; publish final label/proof diff with context and recheck isolated contradiction. Underspecification not verified implementation bug. PE-29 §3.

### MF-29-06 — Local infeasibility versus global founded model [D,P,X,C]
F←not H,H←not F; old {F}, insert G←F,not G. Cone {G} frozen F IN impossible, global {H} founded. C81 additions:77 local solution,3 expansion,1 global no model. Restricted stable reduct oracle, not exact Doyle algorithm. p15/18 source limits explicit. Task bounded expansion and certificates. PE-29 §4.

### MF-29-07 — FIS selected proof boundary and conditional derivability [D,P,X,C]
In fixed positive proof DAG, cut at H and first unaffected predecessor outside descendants(H) on backwards paths from c; H∪Q covers leaves and derives c by induction. B4096 profiles all pass independent path/replay checks;1351 residual includes c,2586 empty. No signed CP completeness. PE-29 §5.

### MF-29-08 — FIS independent-consequent edge case and nonminimality [D,P,X,C]
p13 strict foundations description vs p20 Step5a starts c, returns {c} if independent; if c∈H empty. Alternate proof c←b can avoid selected Q={a} of c←h,a. Boundary not globally necessary/minimal. Preserve scope and selected proof IDs. PE-29 §5.

### MF-29-09 — Opportunistic CP compilation and residual authority [D,P,X,C]
p13 current equivalent SL approximate, hypothetical recursion unresolved; p36 suggests user-invoked FIS. Cache conditional receipt with residuals, discharged hypotheses and rule versions; status validity not unrestricted counterfactual or truth theorem. Task qualify full signed proof semantics. PE-29 §5.

### MF-29-10 — Contextual nogood reuse and bounded transition state [D,P,X,C]
Same assumption IDs not sufficient for reuse without residual proof authority. Fixed finite complete control-state universe implies repeat by pigeonhole if no terminal; labels alone insufficient, updates break bound. Source premise retraction excluded and no optimality. Task budget/residual/escalation and policy. PE-29 §6; MF-28-08–12.

### MF-29-11 — Structured explanation and semantic generalization limits [D,P,X,C]
SUM proposed not implemented; adder 500+200+700=1400, residual D+external roles, p25 AC/AD typo. CP summary not proof of invariance: f(x)=x² gain varies with x. Preserve replay and admitted interface semantics, no deletion of needed evidence. PE-29 §7.

### MF-29-12 — Challengeable inference authority [D,P,X,C]
Source §6 reifies rule J←not challenge, conclusion needs J and signed original premises. Challenge invalidates one reason, not all support; no challenge not verification. p27 blind backtracking warning. Task rule versions, objection evidence, independent validation. PE-29 §7.

### MF-29-13 — Embedded belief mirroring and identifier correction [D,P,X,C]
UB[J] rule presence and signed mapped premises; default nonbelief assumes complete modeled inventory, not observation of actual agent. p28 N5 reused/N2 positive contradicts prior N3; candidate fresh N6 and N3 justification, N2 and unsupported N5 OUT. Same inference rules across agents assumption p29. PE-29 §8.

### MF-29-14 — Ordered feasible alternative selection [D,P,X,C]
p33 PA_i,ROA_i,NSA_i; independent fixed availability and no extra supports imply earliest feasible unique or none; not arbitrary nonmonotone program. Reconsideration and explicit policy separate from truth. PE-29 §9.

### MF-29-15 — Cached conditional representative versus exclusive live selection [D,P,X,C]
p34–35 SR earliest PR, CP compiles R_i←PR_i; select2 then restore1 with2 still supported, both cached R labels IN despite unique SR. E512 three-step trajectories,1536 states,153 multiple propagation. Restricted simulation not source code; live selection gate separate from evidential validity. PE-29 §9.

### MF-29-16 — Binary reason maintenance versus graded uncertainty and retention [D,P,X,C]
Source pp35–38 extensions reported not replicated, opinion binary vs graded belief; no probability policy or general storage/performance guarantee. Retain provenance sufficient to rederive/repair, bounded resource and semantic-profile authority; no unbounded self-modification. PE-29 §§7,10–12; MF-27.

### PE-29 proof queue and evidence ledger

Q1–Q10 in PE-29; source explicit nontermination, local boundary limit, CP approximate strategy, retraction omitted, fast-path qualification, FIS independent consequent, p25/p28 identifier corrections, representative cache witness. Executed §11:24192+4096+81+64+512+729=29674 outer profiles; heterogeneous, no production tests or actual source implementation. Prior387 IDs preserved, not requalified. Targeted ScholarGPT and MIT metadata only. No broad review, code, CI or official OI changes.

**Historical stop (revision 24):** PE-01..29 extracted; Batch A12/12, Batch B17/20. All403 grouped MF entries pending final qualification. Next PE-30 U29 after owner continuation. S01–S12 ON HOLD.

## 32. PE-30 — Assumption-based truth maintenance, label algebra, revision and bounded context search

Source [PE-30](PE-30-U29-an-assumption-based-tms.md), U29 de Kleer Artificial Intelligence28(2)127–162,1986,36pp exact hash; all extracted sections and page layouts inspected, selected pages high-resolution. ScholarGPT DOI/OpenAlex exact match. Basic positive Horn profile; reconcile MF-09-07–16 and PE-28/29; all PENDING. LS2/4/5/8/9.

### MF-30-01 — Assumption decision, datum and context identity [D,P,X,C]
A→a separates assumed content and decision; one-to-many/many-to-one, not equivalence. Derived assumptions may make distinct characterizing sets yield same closure. Solver sees structure, ATMS atoms; canonical scoped identity and independent rule authority. PE-30 §2; MF-09-01/07.

### MF-30-02 — Good context downset and relative membership [D,P,X,C]
Finite positive Horn closure monotone in E, bottom-support upward closed; G downset. For good E, n holds iff some label environment subset E, inconsistent E excluded even if classical entailment vacuous. Empty label distinct {∅}, empty nogood fatal base. PE-30 §3; MF-09-07–09.

### MF-30-03 — Unique minimal consistent antichain [D,P,X,C]
L=min of good supporting environments; finite minimal-below property proves consistency/soundness/completeness/minimality and uniqueness. Nogoods min bad set. No truth beyond admitted J. PE-30 §3; MF-09-09.

### MF-30-04 — Necessary absence versus unsupported status [D,P,X,C]
p145 sole consequent insufficient: A→a,B→a,A→bottom allows a under B; even without B, adding a directly need not imply A or bottom. Necessarily absent iff E∪{n} derives bottom; empty-label out excludes false for disjoint categories. True monotonic only add-only while empty good. PE-30 §3.

### MF-30-05 — Antichain AND/OR and safe consistency projection [D,P,X,C]
Union of alternative supports, cartesian unions for conjunctive antecedents, min and filter nogood supersets. Upward-closure algebra; safe by subset monotonicity. p150 each rule antecedent intersection contained in head contexts, not generally equal. PE-30 §4; MF-09-10.

### MF-30-06 — Source lattice reproduction and minimal elements [D,P,X,C]
L1={AB,BCD},L2={AC,DE},nogood ABE; products ABC,ABCD,ABDE,BCDE; retain ABC,BCDE, 28/32 good,3 supporting contexts. These are minimal elements not generally single meet (BC not supporting). B8000 antichain triples,4928 empty joins, oracle agreement. PE-30 §4.

### MF-30-07 — Founded raw propagation and finite convergence measure [D,P,X,C]
Seed assumptions, union rule products, normalize; upward represented membership bits strictly grow on productive update, ≤|V|2^|A| strict increases with finite inventory/fair scheduler. Sound by firing induction, complete by finite proof; cycles cannot self-seed. Source finite assumptions alone needs scheduler conditions. PE-30 §5; MF-09-11.

### MF-30-08 — Insertion-order oracle and add-only pruning [D,P,X,C]
A794 programs,6352 contexts,241 empty nogood;13345 orders,51756 prefixes all match per-context closure. Raw supports monotone and good contexts shrink, label count not monotone. Prune inconsistent supports only while nogoods persist; no completion claim mid-update. Not source LISP algorithm. PE-30 §5.

### MF-30-09 — Overlapping consistent contexts and exactly-one boundary [D,P,X,C]
Incompatible contexts can share premise, not disjoint partition of data. Pair nogoods enforce at most one, C(m,2) unordered pairs; empty environment remains admissible. Exactly-one requires completion or disjunction semantics. PE-30 §6; MF-09-13.

### MF-30-10 — Guarded defeasibility versus destructive retraction [D,P,X,C]
Guard s in rule, contradict s for monotone epoch disable; direct deletion can remove nogoods and recover suppressed supports. A→x,C→x,A→bottom,AB→bottom: remove A→bottom restores N=AB,Lx={A,C singleton alternatives}. Preserve J/recovery provenance, rebuild; no unqualified retraction-free claim. PE-30 §6; MF-09-15.

### MF-30-11 — Search trace source corrections and semantic simplification [D,P,X,C]
e_i(x) same injective factorial, x≠y,y≠z; two exact solutions (0,1,0),(1,0,1). p135 step11 wrong contradiction mark, p136 step6 z=0 not z=1. 24 vs14 scheduled calls not measured time, source recognizes no factorial needed. F8 checks. PE-30 §7.

### MF-30-12 — Compact exponential ATMS output construction [D,P,X,C]
2k assumptions paired, each pair alternative support xi, conjunction all xi→q; 2k+1 rules, exactly 2^k minimal supports, no nogoods. E k1..10 sizes2..1024. Sperner bound prior MF-09-12. Bound output and joins, partial result not complete. PE-30 §7.

### MF-30-13 — Unouting and compiled-rule scope [D,P,X,C]
p156 initially AB nogood blocks substitution, C alternative makes BC valid; cached failed inference not permanent absence. Explicit context-independent rule and proof/authority may avoid duplicate work; companion [8] full protocol not examined. PE-30 §8.

### MF-30-14 — Bitset intern and indexed nogood safety [D,P,X,C]
a⊆b iff a&~b=0, union OR; fixed bit mapping. If E good, any new nogood after adding a contains a; indexed check sufficient with current complete index. Version consistency cache, size comparison inclusive unless equality separately handled. PE-30 §8.

### MF-30-15 — Class, garbage collection and lazy contradiction scope [D,P,X,C]
Class membership independent of status; closed-use/projection contract needed for assumption GC, not historical identity loss. Source ~30% experience untested. Lazy labels must force contradiction maintenance or return residual. PE-30 §8.

### MF-30-16 — ATMS authority and completion contract [D,P,X,C]
Positive Horn basic ATMS, not arbitrary signed defaults/disjunction or exhaustive domain solver. Keep completed label vs budget residual, known contradiction vs domain invalidity, support and actual selection, snapshot and semantic receipts separate. PE-30 §§9–11; MF-28/29.

### PE-30 proof queue and evidence ledger

Q1–Q8 in PE-30. Source trace discrepancies, single-consequent absence qualification, local rule containment, oneof boundary, finite output complexity, retraction restoration. Executed §10:794+8000+32+1+10+8=8845 outer units; 13345 insertion orders/51756 prefixes separately, no source LISP/production tests. Prior403 IDs preserved, not requalified. Targeted ScholarGPT DOI only; no broad review, code, CI or official OI changes.

**Historical stop (revision 25):** PE-01..30 extracted; Batch A12/12, Batch B18/20. All419 grouped MF entries pending final qualification. Next PE-31 U31 after owner continuation. S01–S12 ON HOLD.

## 33. PE-31 — Belief-like representations, epistemic measurement and causal use

Source [PE-31](PE-31-U31-standards-for-belief-representations-in-llms.md), U31 Herrmann/Levinstein arXiv2405.21030v2 14Mar2025,29pp exact hash; extracted substantive text and layouts examined, critical pp8,13,22 visually inspected. ScholarGPT exact version metadata and DOI match, no journal-version collation. Four graded adequacy conditions, not belief existence or sufficiency proof. LS2/4/5/8/9. All PENDING.

### MF-31-01 — Computational DAG versus semantic dependency graph [D,P,X,C]
Finite decoder inference DAG and unrolled generation do not imply semantic or audit control acyclicity. Training objective neither entails nor excludes truth tracking. Source §2–3 simplified architecture not universal model specification. PE-31 §2.

### MF-31-02 — Internal probe versus assertion and external authority [D,P,X,C]
z=h_theta(x), d(z) separate probe, P_theta output distribution distinct. Fig1 p8. White-box access conditional; closed API no hidden-state inference from availability of outputs. Version, layer, position, prompt, decoder and evidence snapshot. PE-31 §2; MF-29-13.

### MF-31-03 — Strictly proper Brier score and elicitation conditions [D,P,X,C]
E[(q-Y)^2]=p(1-p)+(q-p)^2, unique optimum q=p under fixed Bernoulli and expected-score objective. A121 rational pairs exact. Report incentive not guaranteed for LLM; no subjective credence inference from score alone. PE-31 §3; MF-10-17.

### MF-31-04 — Classification accuracy versus calibration and proper loss [D,P,X,C]
F two constant scores .75,.99 on 3 true/1 false, same 75% accuracy, Brier3/16 vs2451/10000, empirical gaps0 vs6/25. Dataset-specific not population estimate; no threshold adopted. PE-31 §3.

### MF-31-05 — Token probability versus semantic answer event [D,P,X,C]
True .3,False .2,Yes .4,Other .1; normalized T/F=.6, affirmative mass=.7, recognized conditional .7/.9. Full sequence event mapping, abstention and decoding policy needed; observable answer probability not internal credence. PE-31 §3.

### MF-31-06 — Proxy nonidentification and controlled generalization [D,P,X,C]
Truth t, proxy s, matched train t=s, crossed test t≠s; both decoders perfect train,1 vs0 test. C16 truth tables,4 train perfect, crossed correct counts0:1,1:2,2:1. Source p13 >80→40–60% source-reported only. Group splits and independent semantics. PE-31 §4.

### MF-31-07 — Scoped semantic equivalence and compositional richness [D,P,X,C]
Paraphrase only under admitted equivalence and fixed context; compound scores need testing, not fabricated by projection. p16 specific strict/weak numeric comparison not general equivalence; negation complement can be equal at .5. Logical acceptance vs probabilistic coherence distinct. PE-31 §§5–6; MF-27-02.

### MF-31-08 — Joint probability feasibility and local-bound counterexample [D,P,X,C]
c=M p,p≥0,sum p=1 iff declared finite truth-vector convex hull. Three events each .5, pair intersections0 locally valid impossible jointly (union1.5). Pairwise constraints not sufficient; joint feasibility needed. PE-31 §5; MF-10-22/27-13.

### MF-31-09 — Exact three-event feasibility interval and oracle [D,P,X,C]
Triple t between max(0,u+v-a,u+w-b,v+w-c) and min(u,v,w,1-a-b-c+u+v+w); atom nonnegativity iff interval nonempty. B15625 denominator4 profiles,417 local,329 joint,88 local only;330 compositions verify. All8 atoms permitted; additional constraints restrict. PE-31 §5.

### MF-31-10 — Coherent alternative world and epistemic nonuniqueness [D,P,X,C]
Point mass on wrong world coherent, uniform world measure coherent but may uninformative. Complement-only swap ambiguity not necessarily full algebra symmetry. Coherence projection not empirical internal measurement. PE-31 §6.

### MF-31-11 — Uniform decoder impossibility by feature collision [D,P,X,C]
z=d*t balanced domain/sign; four deterministic decoders each2/4, domain-aware d*z correct. Finite exact decoder exists iff labels constant on feature fibers; majority gives upper bound. No universal extrapolation. PE-31 §7.

### MF-31-12 — Orthogonal directions and shared decoder scope [D,P,X,C]
Domain vectors(t,0),(0,t) orthogonal but w=(1,1) classifies all4. Angle alone not proof of no common decoder; method-relative uniformity requires broad heldout coverage, predeclared schema. PE-31 §7.

### MF-31-13 — Observational equivalence and selective causal intervention [D,P,X,C]
Natural z=u=t, M1=z XOR r,M2=u XOR r identical, z-only edit distinguishes, broad edit degrades both. E16 assignments,4 natural,4 targeted,4 broad. Decodability and causal use distinct; actual role and off-manifold controls needed. PE-31 §8.

### MF-31-14 — Task-relative use and redundant causal pathways [D,P,X,C]
r=1 true feature can produce false assertion under inverted task; output change not appropriate belief-role by itself. OR redundant pathways single ablation null but joint edit effect. No intent attribution, no empirical intervention. PE-31 §8.

### MF-31-15 — Diachronic context and dependent repetition [D,P,X,C]
Conditionalization requires positive evidence mass and fixed update assumptions, source leaves norm open. Same .8 marginal reliability gives .8 perfectly correlated majority vs .896 independent. No confidence multiplication, versioned external evidence and holder identity, not hidden beliefs. PE-31 §9; MF-24-10/25-04/27-16/30-16.

### PE-31 proof queue and evidence ledger

Q1–Q9 in PE-31. Source-reported empirical results not independently replicated. Executed §11:121+15625+16+4+4+16+2=15788 outer units; oracle330 separate; exact finite mathematical checks not real LLM tests. Prior419 IDs preserved, not requalified. Targeted ScholarGPT arXiv and DOI metadata only; no broad review, code, CI or official OI changes.

**Historical stop (revision 26):** PE-01..31 extracted; Batch A12/12, Batch B19/20. All434 grouped MF entries pending final qualification. Next PE-32 U32 after owner continuation. S01–S12 ON HOLD.

## 34. PE-32 — Distributed constraint satisfaction, emergent schema and sequential control

Source [PE-32](PE-32-U32-schemata-and-sequential-thought-processes-in-pdp-models.md), U32 Rumelhart et al. 1986 MIT Press ch14 pp7–57,51pp exact local hash recorded (prior source register lacked hash). ScholarGPT three matching-title records with edition/author-list limitations, 1986 bibliography corroborated. All page layouts and substantive sections examined, critical formula/panels visually checked. LS2/4/5/8/9. All PENDING.

### MF-32-01 — Distributed pattern versus semantic object [D,P,X,C]
Source pp8,20–21,56 schema coalition not individual unit or stored object. Distinguish topology/weights/activations/dynamics/decode/truth. Neural fit not logical support, semantic definition or calibrated belief. PE-32 §2; PE-03,MF-31-02.

### MF-32-02 — Goodness function normalization and additive field [D,P,X,C]
p11 displayed net lacks plus, prose additive; p13 symmetric double sum without half. With W symmetric zero diagonal, G*=1/2 aᵀWa+eᵀa, ΔG*=δh_j. Literal printed G fails ascent for w=-2,e=(3,0),state01→11, G*+1, printed -1. Explicit correction or counting convention required, no claim implementation used defective expression. PE-32 §3.

### MF-32-03 — Bounded continuous relaxation and nonfinite convergence [D,P,X,C]
a'=a+h(1-a) for h>0 else a+ha, |h|≤1 preserves interval; clipping or bounded step needed outside. B45 profiles16 overshoots, clipped monotone. h=.5 from0 approaches1 but never exact finite; interior h=0 stationary may saddle. Bounded objective values converge, not automatically states or global optimum. PE-32 §3.

### MF-32-04 — Finite asynchronous ascent and local/global separation [D,P,X,C]
Fixed finite binary symmetric W, fixed e, tie hold; strict changes raise G*, ≤2^n-1; fair sweeps stop at coordinate local max. w3,b=-1 each gives 00 local vs11 global. A3375 nets,27000 states,81000 coordinates,31320 strict,7524 fixed,1902 suboptimal. No finite continuous or runtime theorem. PE-32 §3.

### MF-32-05 — Synchronous, asymmetric and changing-input limits [D,P,X,C]
Synchronous negative interaction can oscillate or decrease G*; A91 decreases. Asymmetric two-node example cycles with coordinate updates; changing e alters potential at fixed a. Fixed landscape ascent not outer-loop termination. PE-32 §§3,8; MF-26-09,29-10.

### MF-32-06 — Projected goodness envelope versus feasible trajectory [D,P,X,C]
H(c)=max_{π(x)=c}G*(x), projection merges distinct states. F8 microstates G=2x1+x2-4x1y+4x2y, counts projection peak2→5 but actual100→101 2→-2. Plane slices not whole landscape or reachability, basin depends on schedule/start distribution. PE-32 §4; MF-12-17.

### MF-32-07 — Clamping versus finite bias [D,P,X,C]
Clamp restricts state space; external bias changes G. M>|e_j|+sum|w_ji| ensures sign under bounded other activations; E500 profiles pass. Not instant exact continuous clamp or future-weight guarantee. PE-32 §5.

### MF-32-08 — Hard admissibility versus soft penalties [D,P,X,C]
Finite nonempty feasible set, v=0 feasible and≥1 outside, M>range(f) implies all global maximizers feasible, not local optimizers. G3773 profiles,321 allow infeasible maxima,2068 bound cases all pass. Mutual inhibition not exactly-one, evidence authority cannot be traded against fit. PE-32 §5; MF-30-09.

### MF-32-09 — Pairwise log odds versus agreement frequency [D,P,X,C]
w=ln(p00p11/p01p10), sign determinant/covariance. Positive table 800,99,100,1 agrees majority yet OR<1; converse possible. C4096 tables,160 independence,60+60 sign mismatches. Source prose corrected, odds formula retained. Association not causation or implication. PE-32 §6.

### MF-32-10 — Smoothing and log-linear intercept qualification [D,P,X,C]
Positive cells required, source .00001 smoothing. For exact two-bit Gibbs coefficients b1=ln(p10/p00),b2=ln(p01/p00), not general marginal log odds; example counts1,1,1,4. No attribution of exact Gibbs claim to source. Finite counts not impossibility proof. PE-32 §6.

### MF-32-11 — Higher-order distribution nonidentification [D,P,X,C]
D even parity atoms3/16 odd1/16, reverse in other; identical pair marginals1/4 and marginals1/2, w/b zero, P111 differs1/16 vs3/16. Pairwise data insufficient for full joint semantics, require higher-order constraints or validated latent factors. PE-32 §6; MF-27-13/31-09.

### MF-32-12 — Prototype illustration and dataset limits [D,P,X,C]
40 room descriptors,80 descriptions from two subjects, modified data not formal experiment; no raw weights/held-out validation. 2^40 state space, reported five prototypes under described starts not global count. Fig11 A free/B bed/C oven vs caption assignments, Fig5/6 and Fig10 identifier discrepancies. PE-32 §§6–7.

### MF-32-13 — Context-sensitive defaults and overlapping subschemata [D,P,X,C]
Source size slot, bed+sofa context, window/drapes two local maxima; default neither can be higher even if both jointly better than mixed. Coalitions not unique partitions or tree; default filled not independently verified evidence. PE-32 §7.

### MF-32-14 — Presence versus object occurrence and role [D,P,X,C]
Single has-chair bit cannot distinguish one/two chairs; source explicitly acknowledges and proposes role-specific subsets. Preserve object/occurrence/role/context identity and cardinality, do not collapse patterns by similarity. PE-32 §7; MF-15/30-01.

### MF-32-15 — Macrostate transition sufficiency and bounded control [D,P,X,C]
Shared pattern sequential use not universal ban on parallel representation. Deterministic quotient requires same next macrostate for each action across fibers; clear-first-bit witness 10/01. Changing inputs and rule/evidence versions break fixed potential/recurrence assumptions. Timing/consciousness speculative. PE-32 §8; MF-09-20/29-10.

### MF-32-16 — Predicted versus observed state and external proof artifact [D,P,X,C]
Source Figs14–15 feedback/world model, imagined language, external representations. Simulation not independent evidence; preserve child context and actual authorized transition receipt. I4096 set triples,256 premise cases valid syllogism; arithmetic343×822=281946. Validity separate from cognitive explanation, artifact must be checked. PE-32 §8; MF-24-10/31-15.

### MF-32-17 — Single simulated trajectory versus adversarial guarantee [D,P,X,C]
Source 67-unit network (9+18+40), eight lines×5 detectors; center4/corners3/edges2. H5478 legal boards,4520 nonterminal,3191 move-value-sensitive,7861 own moves with winning and nonwinning opponent replies. Corner opening vs center reply draw, other replies allow forced win. Independent minimax not source network replay. PE-32 §9.

### MF-32-18 — Soft search and certified admission contract [D,P,X,C]
Separate goal/heuristic score, admissible state, local/global optimality certificate, independently checked proof/evidence, actual effect and bounded stop. Source goal/timing/cognitive claims speculative, no LLM equivalence or selected architecture. PE-32 §§10–12; MF-28/29/30/31.

### PE-32 proof queue and evidence ledger

Q1–Q9 in PE-32. Printed normalization and net notation, bounded updates, odds sign, figure identity, local/global and projection, context/simulation boundaries. Executed §11:81000+45+4096+2+500+8+3773+5478+4096=98998 outer units, nested checks separate; no source code or production tests. Prior434 IDs preserved, not requalified. Targeted ScholarGPT and bibliography only. No broad review, code, CI or official OI changes.

**Historical stop (revision 27):** PE-01..32 extracted; Batch A12/12, Batch B20/20 complete within declared scopes. All452 grouped MF entries pending final qualification. Primary-source campaign closed; next owner-directed cross-source reconciliation and proposed literature-review roadmap refinement, not automatic review. S01–S12 ON HOLD. Separate mathematical qualification after authorized literature review.

## Revision 28 — bounded restructuring and progressive qualification

2026-12-09. Owner prioritizes usable preparation. Revision 27's 452 grouped extractions are preserved verbatim in their original sections; original tags, source locators, proof queues and historical stopping statements remain evidence. Earlier historical instructions requiring all qualification only after literature review are superseded by progressive S-unit lifecycle in [MF record standard](MF-record-standard.md). This register remains canonical historical collection; linked atomic register active candidate layer. New source mathematics recorded with stable candidate IDs and provenance; do not renumber original groups. No mathematical disposition promoted.

- [Record standard and qualification protocol](MF-record-standard.md)
- [Complete routing index](MF-routing-index.md) — 452 groups, provisional routes, pinned locators and mentions.
- [Formal candidate starter register](MF-formal-candidates.md) — eight individual records and seed dependency relationships, pending.
- [Mathematical research backlog](MF-research-backlog.md) — ten scoped deferred packages; never waive required premise.

**Preparation disposition:** MF-P1–P4 complete within bounded structural scope; MF-P5 handoff protocol recorded, final roadmap mapping pending conceptual synthesis and approval. Exhaustive atomization, classification of every atomic statement, complete dependency reconciliation and proof replay demand-driven, not pre-review gates. Next: conceptual synthesis of all 32 PE reports and proposed roadmap refinement. S01–S12 ON HOLD; no S00, implementation or OI changes.

## S01 literature-review delta (2026-12-09)

Owner approved R5; S01-LR1 research accepted within targeted scope. [S01 report](../S01-LR1-foundations-of-meaning.md) and [active MF register revision 2](MF-formal-candidates.md) add six atomic candidates MF-A-0009..0014 and contextual clarification to MF-A-0001. Historical 452 groups and prior eight candidates preserved. 14 atomic candidates total, all PENDING independent qualification, no engineering admission. Twelve bounded illustrative checks with replay code in report. Existing MRB/CRB packages cover nonessential extensions; no new backlog entries. Next S02 on owner continuation; S00 and implementation not authorized. Earlier ON HOLD wording historical.

## S02 literature-review delta (2026-12-09)

[S02-LR1](../S02-LR1-graph-representations-of-meaning.md) accepted within bounded research scope. [Active candidate register revision 3](MF-formal-candidates.md) adds MF-A-0015..0022 (22 total, all PENDING); original 452 groups and 14 prior candidate records preserved. Two representation sketches, role-labelled incidence selected as research pilot, 16 illustrative checks with replay code. MF-A-0008/0009/0014 remain pending; no engineering admission. Next R5 dependency step S08 core/B1 on owner continuation; S00/implementation separately gated.

## S08 core/B1 literature-review delta (2026-12-09)

[S08-LR1/B1](../S08-LR1-epistemic-representation.md) accepted within bounded research scope. [Active candidate register revision 4](MF-formal-candidates.md) adds MF-A-0023..0030 (30 total, all PENDING); original 452 groups and 22 prior candidates retained. Qualitative evidence-status contract, 16 status/coverage cases plus 8 shared lineage deletion checks, replay code. No quantitative policy; B2/B3 pending, next S03-I/I1 on owner continuation. No engineering admission or S00.

## S03-I/I1 literature-review delta (2026-12-09)

[I1-LR1](../S03-I-I1-LR1-implication-and-consequence.md) accepted within bounded research scope. [Active candidate register revision 5](MF-formal-candidates.md) adds MF-A-0031..0038 (38 total, all PENDING); original 452 groups and prior 30 atomics retained. 20 bounded cases with replay code and scoped implication matrix. I1 only; I2/I3 pending; next S03/I2 on owner continuation. No engineering admission or S00.

## S03/I2 literature-review delta (2026-12-09)

[S03/I2-LR1](../S03-I2-LR1-finite-positive-inference.md) accepted within bounded scope. [Active candidate register revision 6](MF-formal-candidates.md) adds MF-A-0039..0046 (46 total, all PENDING); original 452 groups and 38 prior atomic candidates preserved. MF-A-0002 selected for finite profile, proof sketch and replay evidence documented without promotion. 64 directed graph inventories +12 controls, I2 shares S03; I3 pending. Next S04 on owner continuation. No engineering admission or S00.

## S04 literature-review delta (2026-12-09)

[S04-LR1](../S04-LR1-ontology-constraints-and-schemata.md) accepted within bounded scope. [Active candidate register revision 7](MF-formal-candidates.md) adds MF-A-0047..0054 (54 total, all PENDING); original 452 groups and prior 46 atomics preserved. 16 replayable fixtures, two versioned vocabulary sketches. MF-A-0046 reused; independent qualification and engineering correspondence pending. Next S07 on owner continuation. No S00/implementation.

## S07 literature-review delta (2026-12-09)

[S07-LR1](../S07-LR1-identity-equivalence-and-context.md) accepted within bounded scope. [Active candidate register revision 8](MF-formal-candidates.md) adds MF-A-0055..0062 (62 total, all PENDING); 452 historical groups and prior 54 atomics preserved. 18 replayable fixtures; MF-A-0004/0022 reused. B2 handoff: origin-specific withdrawal differs after claim-only projection; no production identity/migration or mathematical qualification. Next B2 on owner continuation.

## S08-B/B2 literature-review delta (2026-12-09)

[B2-LR1](../S08-B-B2-LR1-truth-maintenance.md) accepted within bounded scope. [Active candidate register revision 9](MF-formal-candidates.md) adds MF-A-0063..0070 (70 total, all PENDING); 452 historical groups and prior 62 atomics retained. 16 environments per version, one four-change sequence, 80 comparisons; eight B1 lineage cases reused. B3 next on owner continuation. No engineering admission or S00.


## S08-B/B3 literature-review delta (2026-12-09)

[B3-LR1](../S08-B-B3-LR1-belief-revision.md) accepted within bounded scope. [Active candidate register revision 10](MF-formal-candidates.md) adds MF-A-0071..0080 (80 total, all PENDING); 452 historical groups and prior 70 atomics preserved. Two policies on four conflicts, B2 inventory reused, eight policy outcomes and forty controls, replay in report. No engineering admission or S00. Next S05 on owner continuation.


## SKG16 supplemental literature delta (2026-12-09)
[Reconciliation](../S06-S11-SKG16-supplement-reconciliation.md) maps 21 local keys into 11 new active records MF-A-0081..0091 and nine existing-record refinement routes, MF05/MF13 merged. [Active register revision 11](MF-formal-candidates.md): 91 PENDING atomic candidates; original 80 atomics and 452 historical groups unchanged. Replay and archive limits recorded. No engineering admission, qualification promotion or S06 closure.


## S05 literature-review delta (2026-12-09)
[S05-LR1](../S05-LR1-structural-operational-denotational-correspondence.md) accepted within bounded scope; [active register revision 12](MF-formal-candidates.md) adds four PENDING candidates MF-A-0092..0095 (95 total), prior 91 and 452 groups preserved. Ten positive traces and ten adverse controls; no engineering admission or S00. S06 next.


## S06 literature-review delta (2026-12-09)
[S06-LR1](../S06-LR1-information-recovery-abduction-discovery.md) accepted within bounded scope; [active register revision 13](MF-formal-candidates.md) adds five PENDING MF-A-0096..0100 (100 total); prior 95 and 452 historical groups preserved. Five templates, two graphs, twelve checks; no qualification or engineering admission. S09 next.


## S09 literature-review delta (2026-12-09)
[S09-LR1](../S09-LR1-llm-grounding-and-constrained-inference.md) accepted within bounded mock/source scope; [active register revision 14](MF-formal-candidates.md) adds four PENDING candidates MF-A-0101..0104 (104 total), prior 100 and 452 historical groups preserved. No independent qualification or engineering admission. Live model test deferred; S11/I3 next.


## S11 / I3 literature-review delta (2026-12-09)
[S11/I3-LR1](../S11-I3-LR1-software-scientific-correspondence.md) accepted within scoped research; [active register revision 15](MF-formal-candidates.md) adds three PENDING MF-A-0105..0107 (107 total), previous 104 and all 452 historical groups preserved. 16 shared reference fixtures, S09 mock reused. No independent qualification or engineering admission. S10 next.


## S10 literature-review delta (2026-12-09)
[S10-LR1](../S10-LR1-neurosymbolic-integration.md) accepted within bounded mock/source scope; [active register revision 16](MF-formal-candidates.md) adds three PENDING candidates MF-A-0108..0110 (110 total), prior 107 and 452 groups preserved. 24/24 rows, 22 mock proposals, paper-only probability comparison. No engineering admission or independent qualification. S12 next.


## S12 closure and proposed qualification routing — 2026-12-09
[S12-LR1](../S12-LR1-architectural-reconciliation.md) integrates all R5 units without new atomic theorem quota. [Revision 16 active register](MF-formal-candidates.md) remains exactly 110 PENDING records; all 452 historical grouped entries preserved. [First qualification tranche proposal](MF-S12-qualification-proposal.md) routes 25 selected pending IDs (23 roots + 2 parsed prerequisites) for owner review, explicit dependency metadata checked only. Other 85 retain existing records/dispositions; no independent qualification or engineering admission, no mandatory bulk proof. S00 blocked; selected actual correspondence required at gate.


## SG01 literature-review delta (2026-12-10)
[SG01-LR1](../SG01-LR1-representation-foundations.md) accepted within scoped research; [active register revision 17](MF-formal-candidates.md) adds one PENDING MF-A-0111 (111 total). Prior 110 and all 452 historical groups preserved. 12/12 reference fixtures; no independent qualification or engineering admission. SG02 next.
