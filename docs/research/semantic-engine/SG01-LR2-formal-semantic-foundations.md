# SG01-LR2 — Second examination: formal semantic distinctions and representation obligations

**Date:** 2026-12-10. **Scope:** owner-authorized second examination of SG-R01 and SG-R02, LS2/4/5/8/9. Supplement to SG01-LR1 (commit `a1163d11170729f24a7fd2a0d7b8052add252480`). **Disposition:** ACCEPTED_WITHIN_SCOPE as a supplemental research analysis; independent qualification remains PENDING. No engineering admission. No new core literature. This round is analytical; the strengthened replay is in LR3, using the original twelve named fixture families. No new repository identifiers allocated while GitHub access is unavailable.

## 1. Exact source manifest and approach

Reopened the actual two uploaded PDFs and extracted their text again. SHA-256 matches the intake manifest:

- SG-R01: Woods, *What's in a Link: Foundations for Semantic Networks*, BBN Report 3072 / AI Report 38 (November 1975), AD-A022584, 76 PDF pages, `b4ece1fe79b9f8d6051e53792886ea5cc3cd9311141c00f8a9e04b583ca121d1`. Printed page n is PDF page n+4 in the targeted body. Targeted §II.2–5; §III.3–10; §IV.1, §IV.3–6; §V opening. OCR-like embedded text is imperfect; rendered printed pp.36 and 66 visually inspected. The supplied report, not later reprint, governs citation. Prior ScholarGPT exact Woods lookup was unresolved; do not claim a new bibliographic resolution here.
- SG-R02: Sowa, *Conceptual Graphs*, chapter 5, *Handbook of Knowledge Representation* (2008), DOI [10.1016/S1574-6526(07)03005-2](https://doi.org/10.1016/S1574-6526(07)03005-2), supplied 1035-page handbook, `85c70ecd67109a7b6d4d33bbcad13f6b92af1c1b26d1250c648c2848d39f1fc8`. Printed pp.213–237, PDF p.242 begins chapter. Targeted §§5.1–5.4 and opening 5.5, with emphasis on pp.214,217–223,224–226,230–233. Visually inspected printed pp.214 and 226. Previously resolved ScholarGPT W1553715658. No new ScholarGPT search necessary to read these exact supplied copies; no full ISO standard verification.
- Pinned prior report readback was attempted and failed internally. The exact first-pass reference and its committed report text remain in the conversation; use those, not an assumed latest branch or reconstructed register state. GitHub attempts recorded in LR3. Historical references to 111 active and 452 grouped MF records refer to the last verified SG01 commit, not a new inspection of HEAD.

Round 1 asked whether representation preserves typed occurrences. Round 2 asks what those occurrences mean, which semantics are preserved, and which operations are licensed. Distinguish original-source claims from our formalizations and requirements. Formal proof sketches below are not independent qualification.

## 2. LS2 — critical inquiry and residual questions

### Woods

1. **Does a link have an interpretation determined merely by its label?** §§III.3,6–10 and IV.5 show that identical notation can be used for a value pointer, a predicate on a value, a description, an extensional assertion, or a structural component of proposition content. An algorithm must consult explicit signatures and conventions, not intuitive words. Is the signature expressive enough to distinguish those obligations without forcing every role into a binary predicate?
2. **Can a graph of facts preserve the meaning of an utterance?** §IV.1.1–2, printed pp.39–43, distinguishes a restrictive relative clause from the main assertion and critiques the reduction of both to independent facts sharing a node. Would the representation preserve what was used to identify a referent and what was asserted, even when the resulting fact inventory is the same? An updating procedure is not necessarily an invertible representation of the utterance.
3. **Can logical adequacy and associative search use different representations?** §IV.6.1, pp.61–62, explicitly notes that adding logically adequate quantifier structures can make associative paths less direct and suggests separate indexing may be necessary. This supports an operation-dependent portfolio, not a proof that a particular index preserves semantics. What exact retrieval guarantee and witness are required to connect a discovery view back to its source structure?

### Sowa

1. **Which graph dialect and semantic regime are being used?** §5.2 distinguishes core and extended CGIF, CL dialects, and other languages that support only subsets. §5.5 distinguishes standards, IKL extensions and research CGs. A general “Conceptual Graph” label cannot define a parser, type system or proof checker. Which exact fragment is supported and which valid expressions must be refused?
2. **When is a graph transformation a deduction?** §5.3 pp.224–226 explicitly classifies equivalence, specialization and generalization. Join may add an equality commitment. Which direction is licensed by the premises, and does nested polarity reverse that direction? A structural match or successful join does not prove the new equality.
3. **What does a nested proposition mean?** §5.4 pp.230–233 distinguishes belief, desire, description of situations, quotation and proposition objects. CL as described has no built-in mechanism for interpreting quoted strings as sentences; IKL provides additional machinery. Which minimal record-level distinctions are needed without implementing intensional logic or asserting the existence of all possible propositions?

## 3. LS4 — distinguish value, constraint, and description

Woods §III.6, pp.24–27, develops three possible readings of the target of a height link. A specific value, a constraint on the value, and an intensional description such as someone's height are not interchangeable mathematical objects. §III.7 pp.28–29 distinguishes a functional attribute from an arbitrary binary predicate and suggests a relational interpretation of equality-to-value. §IV.5 pp.52–54 distinguishes possible fillers of a predicate's argument slots from the actual arguments of a proposition occurrence.

Our restricted reconstruction: take sorts Person and Quantity, a declared partial function h:Person ⇀ Quantity, and a predicate C:Quantity→{0,1}. For a named individual j:

- Value assertion h(j)=6 requires h(j) defined, then exact equality (units and coordinate system must be supplied in a real quantity profile).
- Constraint assertion C(h(j)), e.g. h(j)>6, requires definedness and a predicate evaluator. It is not a value whose identity is the integer 6.
- Description term height(j) is a syntax object with a possible denotation under a named model. Its graph identity need not equal the identity of the denoted quantity. If h(j)=h(s), descriptions height(j) and height(s) may still be different source expressions and different dependency-bearing records. This is an operational distinction; it does not deny equality substitutivity in an extensional interpretation.

If a binary relation H(j,v) replaces h(j)=v, H represents a total single-valued function on a selected input domain exactly when for every j there exists exactly one v satisfying H(j,v). Partial function requires at most one v; totality and single-valuedness are separate constraints. With H={(j,6),(j,7)}, both memberships may be well-formed, but neither the selected signature nor I/O labels establish a unique output. A function defined over a tuple of inputs and returning a tuple of outputs uses the same criterion over product domains. This links Woods III.6–7/IV.5 and Sowa's actor discussion pp.220–221. It is a candidate operational formalization, not a general function-inference algorithm. LR3 F10 checks the finite two-input/two-output analog exhaustively.

**New requirement SG01-P2-R1:** separate `term/description`, `predicate or operator signature`, `application occurrence`, `constraint`, and `assertion`; define their evaluation and refusal domains. A descriptor may be encoded using a relation occurrence or expression graph if the correspondence is declared. Do not hardwire a universal ontology or assume all profiles require the same physical record layout.

## 4. LS4/LS8 — assertion, description and identity

Woods §III.5 pp.23–24 (morning/evening star) motivates separate descriptions of a common referent; §III.6 introduces the EGO link to identify what a node is created to represent; §III.10 pp.35–37 gives the assertional/structural distinction and black-telephone ambiguity. The author explicitly says the distinction by itself does not resolve quantificational import. §IV.1 pp.38–45 further illustrates restrictive modifiers and the shared-subpart fallacy. We should not copy EGO as a universal semantic primitive without defining the precise operation and identity conditions.

Our bounded application to source handling:

- Utterance A: a selected object satisfying condition P is asserted to satisfy Q.
- Utterance B: an object selected using Q is asserted to satisfy P.
- Utterance C: two independent observations record P and Q of an already identified object.

Under stipulated common identity and truth, their flattened fact sets can all be {P(a),Q(a)}. The record of selection versus assertion differs; source spans, timing, holder and purpose can also differ. Thus a deterministic recovery of the original assertion-role observation from the flattened fact set is impossible on that declared family (MF-A-0009). This does not claim a comprehensive presupposition or definite-description theory, nor that A and B always differ in classical truth. The input inventory may not establish a shared referent. Sowa §5.4 Fig.5.16 pp.230–232 provides a different kind of boundary: proposition about a desired situation is not an assertion of the situation's existence. Record quotation/claim and interpretation separately; do not flatten nested content into facts of the outer world.

**SG01-P2-R2:** structural edges describe content, assertion acts attach claims to explicit contexts, source occurrence records preserve origin; a content key must not replace occurrence or source key. Act labels alone are not authorization. A separate checked correspondence maps evidence to claims. Use existing MF-A-0014/0015/0017/0024/0038/0051/0062; no duplicate generic information-loss theorem. Relative-clause/descriptor roles are not implemented by the current asserted/quoted toy grammar. Keep CRB-001 for general intensional and natural-language meaning.

## 5. LS5 — logical representation and transformations

Sowa §5.1 pp.214–217 distinguishes concept nodes and relation nodes, ordered valence, graph enclosures for scope, and event/state entities with thematic roles. §5.2 pp.218–222 distinguishes core/extended CGIF, defining and bound labels, equality/coreference, implicit conjunction, unordered node lists inside context and ordered arguments inside relations. Core and extended dialects are not identical to Chein–Mugnier's forthcoming restricted simple-graph profile; SG02 must define that independently. In CL as presented, types can restrict quantifier ranges rather than be syntactic rejection. Do not translate all type mismatches into false or all false statements into validator errors. In particular Sowa's example concerning 23 and elephants presupposes the intended interpretation; predicate membership is not decided just from typography.

**Correction to LR1 abstraction:** arity k:P→positive integers was sufficient for the executed A/B record grammar, but too restrictive as a global candidate. Sowa §5.3 printed p.227 treats propositions as zero-argument relations. Use k:P→N₀ in the general signature, then profile restrictions. A direct binary edge cannot represent a nullary assertion within its stipulated contract; a future explicit propositional/region profile can. Also distinguish expression order, argument order, graph collection order and source order. The first may be semantically significant; the third may be semantically immaterial under Sowa's conjunction rule; the last may still be necessary for source reconstruction. Separate logical equivalence from encoding equality.

### Transformation directions

Sowa §5.3 pp.224–226, Figs.5.9–5.11: copy/simplify are equivalences under the declared coreference conditions; join/restrict specialize; detach/unrestrict generalize. The join example identifies two mouse referents. Let K be a fixed model class and Mod(phi) the satisfying models in K. Write u for independent existential witnesses and v for the common-witness join:

u = (∃x P(x)) ∧ (∃y Q(y)); v = ∃z(P(z) ∧ Q(z)).

v entails u (use z for both); u does not generally entail v. On D={0,1}, P={0}, Q={1}, u true and v false. Joining adds a shared-witness constraint; not a licensed positive inference from u alone. Copying P(x) at the same assignment is idempotent because P(x)∧P(x) has the same truth value; duplicating records does not duplicate independent evidence. Fresh occurrences and variables must be tracked; a graph copy is not automatically a logical copy rule. Under negation the valid implication reverses: ¬u entails ¬v. In the restricted language of conjunction and negation, induction on the unique hole gives positive polarity at even negation depth (monotone) and negative at odd depth (antitone), with fixed sibling interpretation. No extension to arbitrary modalities or higher-order contexts. Sowa p.226 uses polarity for insertion/erasure. The full graphical proof calculus is reserved for SG03/04.

**SG01-P2-R3:** every future transform contract must state its direction (equivalent, strengthens, weakens, or unchecked), exact witness/binding conditions, and context polarity where applicable. Use existing MF-A-0001/0034/0048/0049/0060; provisional distinct specialization is common-witness join and polarity-aware use, to reconcile with existing records at next verified GitHub access. No numeric MF IDs assigned locally. LR3 F12 enumerates all 16 pairs of unary extensions on a two-element domain.

## 6. LS8 — quantification and Skolem dependency

Woods §IV.6 pp.55–60 explains quantifier scope and argues that current internal nodes need not exhaust the actual domain. §IV.6.1 pp.59–62 introduces higher operators with variable/range/restriction/body. §IV.6.2 pp.63–68 describes Skolem functions and lambda abstraction. Printed pp.63–64 associate existential witnesses with surrounding universal variables. Printed p.65 acknowledges difficulty of simply negating a Skolemized expression. Printed pp.66–67 explicitly shows an inner lambda predicate depending on a free outer variable. These source proposals are distinct representations, not interchangeable syntax.

For nonempty finite D and a fixed relation R⊆D²:

- A := ∀x∈D ∃y∈D R(x,y).
- B := ∃y∈D ∀x∈D R(x,y).
- A holds iff there exists a function f:D→D such that ∀x R(x,f(x)). Choose one witness per row; conversely use its value as witness. On finite domains this needs no additional choice axiom.
- B implies A, but equality relation on {0,1} separates them. A function witness may vary with input.

The fresh-function expansion expresses an **existence of an expansion** of the original model, not truth under every arbitrary interpretation of f. R(x,y)=x=y and f(x)=1−x provide a counterexample to the latter. Skolemization preserves satisfiability in the appropriate expanded language; do not treat it as equivalence under arbitrary fresh symbol interpretations or as exact syntactic inversion. Woods p.64's reconstruction remark is about dependency information in his construction. In a broader codec, vacuous quantifiers and original spelling/order can be lost; e.g. ∀x P(x) and ∀x∃y P(x) with unused y lead to the same quantifier-free Skolem matrix under nonempty domains, so original source form not recoverable without auxiliary metadata. The selected finite theorem is not general first-order proof qualification. F11 compares all 16 relations on two elements and all four possible functions, with explicit shared-witness counterexamples.

For a restricted quantifier, a profile may define ∀x∈D (C(x)→B(x)) and ∃x∈D (C(x)∧B(x)), where C is the restriction and B the body. Under an empty restriction the first is true and second false; this is not a guarantee of actual referent existence or coverage. A range is a declared semantic domain, not the inventory of graph nodes unless completeness is independently established. This is a requirement for SG04, not implementation in SG01. General numerical quantifiers, Skolemized denial and higher-order/lambda evaluation are deferred unless a later selected profile needs them. Existing MF-A-0036/0046/0048/0049 and MRB-001/005 provide routing leads.

## 7. Source-level fact-check notes and limits

- Sowa p.214 prose lists Boston as a type, while the displayed Fig.5.1 box is City: Boston and the formula uses City(Boston); later CGIF p.219 also uses City. This is a source inconsistency visible on the supplied page, not an alternative ontology inferred from a typo. Use City/Boston as type/name respectively for that example with the discrepancy documented. Some CLIF renderings p.219 use lowercase city while CGIF uses City; preserve original spelling if source fidelity is required, and do not assert arbitrary identifier case-insensitivity. No full dialect validation performed.
- Sowa p.218's type mismatch example is not the specification of our strict validator. A typed semantic predicate, an admissibility condition and an epistemic status require separate outputs. Sowa p.222 states logically equivalent translations among conformant CL dialects, not syntax-preserving bijections between every representation. No claim of tested CL interchange.
- Woods §IV.6.1 p.62 directly supports an auxiliary indexing possibility. Do not conflate a discovery index with the authoritative semantic carrier or presume arbitrary graph paths are implications.
- Woods §II.2–5 presents procedural criteria for meaning in intelligent systems; distinguish the author's broader philosophical programme from our limited source-linked operational contracts. No general theory of natural-language understanding, human mental entities or symbol grounding established.
- Sowa §5.3 proof-length and completeness claims are source-reported; their full proofs, empirical performance and standards conformance not reverified here. No performance-based competition in R6.

## 8. LS9 — assumptions and compatibility requirements

Declare model class, domain membership and definedness, signature and roles, binding and coreference, equality versus occurrence identity, polarity, assertion scope, exact operation, evidence origin/version, and coverage. Mark unknown, unsupported and malformed separately from false. Any transform claiming equivalence must specify which observation is preserved. An auxiliary projection may preserve a particular lookup without supporting source reconstruction or entailment; no silent fallback. A join that is a candidate for discovery is admissible as proposal, not factual admission until its identity constraint is independently justified. Where a missing essential proof affects the chosen scope, block that capability rather than defer the proof while accepting it.

## 9. Register routing (local, uncommitted)

Retain the 111 active and 452 historical records at last verified SG01 commit. MF-A-0111 remains PENDING; no status change. Three focused extensions to evaluate against the live register before assigning IDs: (P2-C1) function graph iff total/single-valued relation on specified input/output domains, as actor/attribute contract; (P2-C2) common-witness specialization and polarity-sensitive replacement, preferably refine existing MF-A-0001/0034/0049; (P2-C3) finite dependent-witness expansion versus fixed interpretation, examine as specialization of existing binding/witness obligations. New record only if distinct and necessary. Scope and description/claim/source collision reuse MF-A-0009/0014/0015/0024/0051/0060/0062. MRB-010 selected canonical/codec and transform correspondence; MRB-001 quantified/general logical extensions; CRB-001 broad intensional/NL theory; CRB-002 identity/ontology; CRB-004 general scientific expression equivalence. No new backlog package or official OI change. SG02, SG03/04 and SG06 have explicit handoff obligations; no automatic extension of their core bibliography.

**Stop:** LR2 analytical review complete. LR3 performs the independent-by-method finite discriminators and codec hardening, not a new research unit. Neither round claims independent reviewer qualification or actual Graph Engine compatibility.