# S01-LR1 — Foundations of meaning: semantic objects, truth and grounding
**Date:** 2026-12-09. **Disposition:** ACCEPTED_WITHIN_SCOPE (research-only, targeted reading and candidate extraction); all mathematical records PENDING independent qualification. Owner approved R5 and authorized bounded literature review with LS2/4/5/8/9, small core selection, progressive MF extraction and later formal proof/application. Pinned main c649940b48dbada621640e3283bfa049ac7aa55a. No S00, implementation, new graph carrier, architecture choice or official OI change. S02 not started. Focused critical review, not systematic survey, full independent proof of source metatheorems or new theory of consciousness.

## 1. Selection and evidence manifest
Retain three R5 core publications, no replacement or added core source. Criteria: complementary conceptual objects, formal truth semantics and grounding; relevance to S01/CQ-01; accessible primary passages; bounded reading. ScholarGPT OpenAlex searches 2026-12-09: 'Corcoran Sentence Proposition Judgment Statement Fact' (first 5 of reported 823), 'Tarski Semantic Conception of Truth Foundations of Semantics' (first 5 of 2465), 'Harnad Symbol Grounding Problem' (first 5 of 2933). Counts are service-reported matches, not screened literature or unique studies. Corcoran exact match W379102266, 2009, DOI null, external PDF https://philpapers.org/archive/CORSPJ-2.pdf not collated. Tarski initial result W4243521934 is Fitch's review, explicitly excluded; Harnad initial results related works, not original. Targeted DOI lookups confirmed Tarski W3183889129 doi:10.2307/2102968 and Harnad W2107019937 doi:10.1016/0167-2789(90)90087-6. Web search obtained primary links; no related publications selected.

| Source ID | Bibliography and version | Evidence examined |
|---|---|---|
| S01-R01 | John Corcoran (2009), Sentence, Proposition, Judgment, Statement, and Fact: Speaking about the Written English Used in Logic. U03 CORSPJ-2.1.pdf, pp71–103; [PE-02](primary-examination/PE-02-U03-sentence-proposition-judgment-statement-fact.md). | Exact Library file, 230301 bytes as reported; original local mount absent, direct source snippets reopened by title/scoped search: abstract, pp72–74,78,87,94–95,98–101. Prior full PE-02 examination reused, no new hash or full reread, no external version comparison. |
| S01-R02 | Alfred Tarski (1944), The Semantic Conception of Truth: and the Foundations of Semantics. Philosophy and Phenomenological Research 4(3),341–376. [DOI](https://doi.org/10.2307/2102968); [university-hosted scan](https://sites.ualberta.ca/~francisp/Phil426/TarskiTruth1944.pdf). | Web PDF 37 physical pages including cover; inspected printed p343 screenshot; targeted pp341,343–345,348–355,357–361,363–365 excerpts (§§4,8–13,15–20 portions). Paper available but not full cover-to-cover reread. No local digest. |
| S01-R03 | Stevan Harnad (1990), The Symbol Grounding Problem. Physica D 42(1–3),335–346. [DOI](https://doi.org/10.1016/0167-2789(90)90087-6); [author-hosted HTML](https://www.southampton.ac.uk/~harnad/Papers/Harnad/harnad90.sgproblem.html). | Abstract, §§1–3.2 and excerpts through grounding proposal, concluding paragraphs and notes 5–21; HTML has figure/table placeholders, not print collation; ScholarGPT OA record points to later arXiv submission cs/9906002, not independent paper. No byte hash, no replication. |

## 2. Corcoran — LS2/4/5/8/9
**LS5 argument map:** recommended distinctions → ambiguity/use-mention and identity → roles of expressions/acts → sentential functions → implications and pragmatic implicatures → explanatory framework. PE-02 documents numbered sections; source reopening focuses on introduction, §§6–9 and conclusion.
**LS4:** recommended senses separate expression types, meanings, private belief-changing judgments, public assertion events, and states of affairs. An exact quotation may preserve linguistic form without resolving intended content; an indirect report may preserve content while changing wording. One string can express several contents depending on context, and several strings can express one content. A proposition can be entertained, questioned, assumed or asserted; not every occurrence commits the agent to its truth. Logical consequences of stated content differ from pragmatic information drawn from the act. The timeless/intensional ontology is a philosophical recommendation, not an engineering axiom. Tarski treats interpreted sentences as truth bearers; Corcoran reserves primary truth for propositions. Reconcile through declared interpretation, not identical ontology.
**LS2:** (1) Does identical expression entail identical proposition? No, pp73/78 ambiguity and quotation examples; use scoped context map. (2) Does assertion imply speaker belief or content truth? Not as deductive consequence; pragmatic presumptions require additional evidence. (3) Can a content-equivalent paraphrase replace original evidence? Not for occurrence/source-level queries; source and binding/version preserved independently.
**LS8:** pp72–74/87 confirms intended distinct categories and derivative truth senses; p98 disclaims a satisfactory general account of implicatures; avoid universal pragmatic calculus. p99's Goldbach example presupposes determinate truth in intended arithmetic, not derivability; no resolution of Goldbach claimed. Claims about facts/eternity and historic terminology not independently established. Reuse PE-02 MF-02-01/02/03/05/08/11 without promoting them.
**LS9:** sufficient context, typed acts/content, fixed logical profile, evidence for actor/intent (not inferred from LLM output), interpretation may be partial/ambiguous, expression equality distinct from semantic equality and source identity. Our mathematical model stipulates resolved cases, not all natural-language meaning.
**Mathematical extraction:** MF-A-0009 contextual factorization (shared with Harnad, specialization of MF-15-03); MF-A-0014 evidence correspondence problem. Candidate coding guidance: source identity survives normalization, mention distinct from assertion, context-aware resolution and refuse silent merges where meaning differs.

## 3. Tarski — LS2/4/5/8/9
**LS5:** exposition §§1–13: adequacy/formal correctness → T-equivalence schema → semantic closure/antinomy → object/metalevel → recursive satisfaction → truth and consequences. Part II responds to objections including redundancy, philosophical usage and application. Selected sections relevant to S01, not full polemic.
**LS4:** material adequacy constrains a definition of truth through every appropriately named sentence and its object-language counterpart. The schema alone is not a definition or discovery procedure. Recursive satisfaction applies to open formulas; sentence truth follows for closed formulas. Naming/content cannot be swapped. §§8–10 distinguish semantic closure from hierarchy and logical resources needed for a definition. This does not imply a graph must be globally acyclic or an engine can prove all truths.
**LS2:** (1) Does checking T-equivalences independently verify intended world? No; interpretations can each satisfy their own equations. Need independent interpretation/evidence. (2) Does recursion over sentences alone suffice for quantified language? Not generally; open subformulas require assignment-aware satisfaction. (3) Can stored 'verified' flag certify itself or all future statements? No; liar conditions and relative language hierarchy restrict semantic self-application, independent receipt separate from label.
**LS8:** p343 screenshot confirms use/mention and adequacy example; p344 explicitly treats T as schema, not a single definition. §12 says material adequacy determines extension, not intension or actual algorithm. We reconstruct finite named extension uniqueness and collision necessity only. §§10–12 wider definability and incompleteness claims source-reported; require exact formal hypotheses (expressivity, metatheory, soundness/effectivity as applicable), not independently proved. §§16 and19 distinguish truth-definition from mechanical truth criterion. Prior PE-05 is a different author's lambda-formalism result; PE-26 treats a different Tarski text/antinomy.
**LS9:** fixed classical language/interpretation, syntax/name correspondence, nonempty domain, well-defined interpretations, finite well-founded formulas and variable assignments for our fragment; meta/object distinction. Adequacy relative to all sentences in declared scope, incomplete enumeration not universal adequacy. Inconsistent model family not factual support.
**Mathematical extraction:** MF-A-0010 truth-label existence/uniqueness on named domain, MF-A-0011 free-variable locality, MF-A-0012 consistent model-family refinement; enrich MF-A-0001 without duplicate. Candidate coding guidance: explicit model/profile, typed naming, binding-safe evaluation, separate missing evidence from false/conflict. General truth definability and arbitrary self-reference reserved under existing MRB-001/005 and CRB-001.

## 4. Harnad — LS2/4/5/8/9
**LS5:** symbolic system criteria → grounding challenge/Chinese dictionary and Chinese room thought experiments → discrimination/identification → iconic/categorical representations → elementary names and symbolic combinations → proposed learning mechanism and formal/behavioral tests. Read primary HTML excerpts and conclusion; figures are placeholders.
**LS4:** distinguishes arbitrary symbolic forms, sensory analog representations, category-specific discriminative features, category names and compositional descriptions. Connectionism proposed for learning features, not established necessity or completed experiment. Discrimination differs from identification. Engineering analogue is independently validated correspondence to code/snapshot, observation or mathematical reference, not intrinsic cognition. A predicate may have declared meaning without verified instance truth; source pointer may exist without correctly referring to evidence.
**LS2:** (1) Can structural representation identify intended category uniquely? Not where observations collide but required labels differ; finite factorization captures information loss, not consciousness. (2) Does learned feature fit identify all future categories? No; learning provisional and proposed features may change; test profile/coverage. (3) Does correct composition establish true statements or subjective meaning? No. Compositional map can preserve evaluation given verified primitive meanings/operators, not certify external world, empirical accuracy or consciousness.
**LS8:** note10 confines necessity of grounding to cognitive modelling, not all AI applications; conclusion does not guarantee subjective meaning. Proposal conceptual with no full formal analysis, no independent behavioral replication; historical connectionism/human-scale claims not present-day AI evidence. No inference that closed LLMs lack or possess belief.
**LS9:** fixed task/category set, observations/feature map, resolved target labels for exact theorem; potentially partial evidence and changed environment; composition requires compatible operators and correct primitive grounding; behavioral evidence relative to tested scope. No universal invariants assumed.
**Mathematical extraction:** MF-A-0009 applies to feature sufficiency; MF-A-0013 compositional evaluation preservation; MF-A-0014 grounding witness contract. CRB-001/005/006 and MRB-007/008 already cover broader cognitive, internal model and neural experiments; do not activate.

## 5. Cross-source synthesis and bounded candidate vocabulary
Operational research terms, not prescribed storage classes or settled ontology:
| Term | Scoped meaning/discriminator |
|---|---|
| Expression type | Formal string/syntax object in grammar; not asserted meaning. |
| Occurrence | Identified position/source/version realization, possibly repeated. |
| Context | Scope, binding, interpretation, language/profile and relevant snapshot/time. |
| Interpreted claim | Content resolved relative to context, ambiguity/undefinedness otherwise. |
| Assertion | Identified event expressing content with assertion role, distinct from quotation/question/hypothesis. |
| Judgment/commitment | Explicit epistemic event/state under holder/profile; not inferred mental process. |
| Interpretation | Mapping of signature to domains/denotations/relations with satisfaction semantics; not evidence. |
| Fact/world state | Target state of affairs or model-relative condition, independent of stored assertion. |
| Truth | Satisfaction of closed formula under specified interpretation, or proposition-relative notion via explicit mapping. |
| Consequence | Model-class inclusion under aligned semantics; see MF-A-0001, not graph adjacency. |
| Evidence | Source or observation plus independently established correspondence and scope; content truth/admission separate. |
| Grounding | Checkable mapping from record/content to source/entity/observation within declared profile; not intrinsic meaning. |
| Unknown | Unresolved interpretation, insufficient evidence, or admissible models disagree; distinguish reason and conflict/cutoff. |
| Admission | Authorized decision based on verification, separate from truth, belief and ranking. |

Minimal candidate contract: carrier occurrence, signature, context, interpretation status, content if resolved, assertion role, evidence correspondence, semantic profile, verification receipt, disposition. No fixed API, database or production design. Two separate relation interpretations of same directed edge a→b: CALLS(a,b) vs CONTRADICTS(a,b). Edge structure alone underdetermines predicate semantics. Two models agreeing on recorded p but disagreeing on missing q establish q is neither entailed nor refuted by p in declared two-model family. Neither model proves real-world facts.
Claim-to-source mapping examples, not repository findings: software occurrence (snapshot, path, source span, AST role, resolved callable binding), CALLS(f,g) only if declared static/actual-call profile and checker warrant it; syntax reference/lexical occurrence alone not dynamic call evidence. Scientific K u=f with source version, binding, dimensions, units and theory; claim that observed solver output satisfies relation requires residual/exactness criteria and evidence, not appearance of equation. Reuse S11; no Supervisor design now. Distinguish invalid source alignment, ambiguity, unresolved evidence, contradictory observations and false evaluated proposition. Actual code/caller checks remain S00/S12.
Residuals: carrier mapping and identity S02/S07; full rule profile S03/S03-I; state/evidence admission S08; LLM S09; composition/behavioral correspondence S05/S11. General philosophical/psychological research remains CRB-001.

## 6. Executed finite research fixtures (12 bounded examples; not production tests)
One small JavaScript reference calculation per discriminator, at most two interpretations per semantic example; F07 enumerates candidate label functions for one fixed interpretation, not additional models. No actual graph, LLM or source algorithm claims. Expected outcomes explicit in code; examples do not independently qualify universal theorems; F03/F04 type/role examples, not evidence of real events. All twelve assertions passed on both attempts. F11 covers only two mixed Boolean inputs, not an exhaustive connective check. Code below standalone research evidence; no code file, dependencies or CI added.
| Fixture | Discriminator | Result |
|---|---|---|
| F01 | same inscription, different content | PASS |
| F02 | distinct inscriptions, shared content | PASS |
| F03 | distinct assertion acts, same content | PASS |
| F04 | quotation is not assertion | PASS |
| F05 | same topology, different interpretation | PASS |
| F06 | two models agree on recorded p, differ on q | PASS |
| F07 | adequate named truth labels are unique on named sentences | PASS |
| F08 | naming collision with different truth values | PASS |
| F09 | free-variable locality for P(x) | PASS |
| F10 | confusable observation cannot classify opposite categories | PASS |
| F11 | faithful Boolean composition | PASS |
| F12 | consistent refinement versus empty model family | PASS |

```javascript
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const factor=(r,f)=>r.every((x,i)=>r.every((y,j)=>x!==y||f[i]===f[j]));
const status=(v)=>!v.length?"INCONSISTENT":v.every(x=>x)?"SUPPORTED":v.every(x=>!x)?"REFUTED":"UNKNOWN";
const cases=[
["F01","same inscription, different content",()=>!factor(["x","x"],["p","q"])],
["F02","distinct inscriptions, shared content",()=>factor(["x","y"],["p","p"])],
["F03","distinct assertion acts, same content",()=>!same(["a1","p"],["a2","p"])],
["F04","quotation is not assertion",()=>["mention","assert"].map(x=>x==="assert").join(",")==="false,true"],
["F05","same topology, different interpretation",()=>{const E=[["a","b"]];const I1={CALLS:E,CONTRADICTS:[]},I2={CALLS:[],CONTRADICTS:E};return same(I1.CALLS,I2.CONTRADICTS)&&I1.CALLS.length===1&&I2.CALLS.length===0}],
["F06","two models agree on recorded p, differ on q",()=>{const K=[{p:true,q:false},{p:true,q:true}];return K.every(m=>m.p)&&status(K.map(m=>m.q))==="UNKNOWN"}],
["F07","adequate named truth labels are unique on named sentences",()=>{const truth=[true,false];const possible=[[true,true],[true,false],[false,true],[false,false]];return possible.filter(t=>same(t,truth)).length===1}],
["F08","naming collision with different truth values",()=>!factor(["n","n"],[true,false])],
["F09","free-variable locality for P(x)",()=>{const P=[0];const g={x:0,y:0},h={x:0,y:1};return P.includes(g.x)===P.includes(h.x)}],
["F10","confusable observation cannot classify opposite categories",()=>!factor(["same","same"],[true,false])],
["F11","faithful Boolean composition",()=>{const p=[true,false],q=[false,true];const decode=(x)=>x===1;return p.every((v,i)=>decode(Number(v)&&Number(q[i]))===(v&&q[i]))}],
["F12","consistent refinement versus empty model family",()=>status([true,false])==="UNKNOWN"&&status([true])==="SUPPORTED"&&status([])==="INCONSISTENT"]
];
const results=cases.map(([id,name,test])=>({id,name,pass:test()}));if(results.some(r=>!r.pass))throw Error("fixture assertion failed");
console.log(results);
```
Exact Boolean/equality comparisons, arrays length 2 except four candidate truth-label assignments; no randomized/numerical tolerance. Not independently authored oracle or general proof. 12 cases refine existing S01 cap.

## 7. MF delta and closure
Extend [MF-formal-candidates.md](primary-examination/MF-formal-candidates.md) with MF-A-0009..0014, all PENDING; preserve 452 groups and eight starters. Add source-linked S01 clarification for MF-A-0001 (same proposition, no duplicate). Every candidate includes scope, statement, source locators, proof sketch or formalization question, evidence, dependencies and correspondence obligation. Standard/reconstructed propositions, not claimed novel theorems or exact formal statements in papers. Review existing CRB-001/002/005/006 and MRB packages; no new package needed (costly theory/empirical work covered). 
**Research disposition ACCEPTED_WITHIN_SCOPE:** three sources examined at targeted depth, all five modes applied, glossary/interpretation examples/source correspondence/unknown witness and 12 bounded illustrative checks recorded, MF update preserved. Not independent proof qualification, implementation acceptance or finalized contract. No blocker to research continuation S02; inaccessible local U03 resolved via Library text, external editions not collated, Tarski/Harnad not read word-for-word. Exact source authority and relevant proofs remain open. Next S02 on owner continuation; S00/implementation remain gated.