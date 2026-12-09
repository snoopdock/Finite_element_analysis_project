# S03-I/I1-LR1 — Implication, logical consequence and counterargument authority

**Date:** 2026-12-09. **Disposition:** ACCEPTED_WITHIN_SCOPE — I1 research-only relation/profile matrix, finite illustrative discriminators and MF extraction. I2 and I3 pending. Owner authorized R5 continuation with ScholarGPT LS2/4/5/8/9, small source selection, bounded scope and no implementation. Pinned main f6e1071d15cfb67038a5a14203255dea4cf33519. Not S03 closure, S00 acceptance, approved architecture, new proof engine, ledger, OI disposition or qualified mathematical basis. No code, dependency or CI changes.

## 1. Selection and evidence manifest
Retain three approved R5 core publications, no additions/replacement. ScholarGPT OpenAlex queries 2026-12-09: "John Corcoran Meanings of Implication" (first 5 of reported 10566); "John Corcoran Counterarguments Counterexamples" (first 5 of 15); "John Corcoran Truth preserving consequence preserving deduction rules" (first 5 of 259). No exact title among initial top five for any; targeted exact previously registered ID lookups returned W149489736 (1973, volume9 issue24), W211170179 (2010), W1246845167 (2014, volume20 issue1); all DOI null, author John P. Corcoran. PhilArchive metadata searches corroborate identity; no broad literature sweep, counts not screened unique studies. Three works by same author, not independent replication. Prior PE-01/04/18 used as analytical context, not substitute for actual source. U02 reprint/PE-16 and U20/PE-23 remain references, not extra core sources. Issue discrepancy U01 registered 9(24) vs U02 reprint note issue25 remains unresolved; no edition collation.

| Source | Bibliography | Actual source examination |
|---|---|---|
| I1-R01 | John Corcoran (1973), Meanings of Implication, Diálogos 9(24),59–76, [record](https://philarchive.org/rec/CORMOI), U01; [PE-01](primary-examination/PE-01-U01-meanings-of-implication.md). | Exact Library file MeaningsofImplicationDialogos.PDF, reported 6168561 bytes, original 18pp per register. Local mount absent; direct indexed excerpts printed pp59–62,64–68,70–72,74–75 reopened; selected page images pp59,61,62,72,74 inspected. No new digest, full word-for-word reread or full visual collation. Original hash retained from R4/PE-01. |
| I1-R02 | John Corcoran (2010), Counterarguments and Counterexamples, English translation of entry pp137–142 of Compendio de Lógica, Argumentación, y Retórica, Trotta, [record](https://philarchive.org/rec/CORCAC-8), U09; [PE-18](primary-examination/PE-18-U09-counterarguments-and-counterexamples.md). | Exact mounted CORCAC-8.1.pdf, five numbered pages, SHA256 f2939227f9da46cdda5aeabe074273f7564f98662e0746908003645498fbdb9a matches PE-18. Full layout text read, pp2–4 rendered, p4 visually inspected. Spanish original and external PDF not collated. |
| I1-R03 | John Corcoran (2014), Truth-preserving and consequence-preserving deduction rules, Bulletin of Symbolic Logic 20(1),130–131 per supplied header and prior PE, [record](https://philarchive.org/rec/CORTAC-4), U07; [PE-04](primary-examination/PE-04-U07-truth-and-consequence-preservation.md). | Exact Library CORTAC-4.1.pdf, 124907 bytes reported, full one-page abstract text reopened. No mounted bytes, new hash or page-image receipt. Abstract, not full-length article or detailed proof; references not separately read. |

## 2. I1-R01 — LS2/4/5/8/9
**LS5 argument map:** §§1–3 distinguish material implication, logical consequence, logical deducibility → §4 contrasts and equivocations → §5 enthymematic senses → §6 truth-presupposing senses → §7 formal, fixed/varying-domain and relative implication, explanatory/judgment grounds → §8 grammar and use/mention → §9 counterfactuals → pp74–75 summary. Direct excerpts cover main discriminators, prior complete PE supplies broader reading.
**LS4:** material relation is truth-functional at intended evaluation; logical consequence says conclusion already implicit in premise; deducibility says a correct derivation is possible, not that someone produced it. Three base senses × explicit/tacit background × with/without antecedent truth presupposition yield twelve uses in summary. Further refinements not disjoint additions to a forced count. Source footnote6 distinguishes ordinary presupposition from technical undefinedness; our factual gate is not three-valued connective. Background must be explicit, not treated as true by syntax. Russell formal implication is universally quantified conditional on a given interpretation, not automatically logical consequence. Relative substitution varies specified symbols uniformly; fixed-domain and varying-domain consequences differ. Ground-consequence (explanatory) versus ground-judgment (evidential) can point in opposite directions, thermometer example p72. Distinguish sufficient antecedent and necessary consequent relative to stated background and profile; do not infer converse or causal necessity.
**LS2:** (1) Does material truth give logical implication? No; p60 actual truth not logical impossibility of countercase. (2) Does modus ponens from A and A→B prove B from A alone? No, p64 identifies extra undischarged premise; explicit support or valid discharge necessary. (3) Can same word or quotation form determine relation semantics? No; p72 and summary reject use/mention as classifier; explanatory ground, observation and counterfactual require separate profiles.
**LS8:** p62 Goldbach example distinguishes trivial material disjunction from author's stronger consequence and derivability senses. Historical text says semantic disjunction known true; do not interpret as settled first-order PA consequence/independence or current Goldbach result. In sound complete classical first-order calculus with standard all-model semantics, syntactic derivability and semantic consequence coincide; Gödel incompleteness does not refute that completeness theorem (arithmetic truth in intended N and effective axiomatic proof differ). Our bounded propositional p,q witness avoids adjudicating author historical semantics, Russell/Bolzano attribution, Goldbach or counterfactual linguistics. pp74–75 confirm twelve senses plus further relations; no forced count of thirteen. P64 premise-smuggling criticism is verified by our finite MP witness. P72 causal/evidential reversal is conceptual example, not empirical identification of cause.
**LS9:** fixed classical language/valuation/model family, shared meanings/bindings, explicit background, proof profile and soundness; factual support needs independent evidence. Substitution must preserve category, roles, logical vocabulary and side conditions. No transfer of fixed intended model truth into unrestricted model validity. No proof completeness claim about bounded procedure.
**Extraction:** MF-A-0031/32/33/37/38; MF-A-0018 remains renaming candidate. Source distinction → typed relation matrix and exact background/receipt boundaries; not one universal implies edge.

## 3. I1-R02 — LS2/4/5/8/9
**LS5:** pp1–2 definition, number examples, principle of fact and principle of form → p3 categorical examples, minimal manipulation, epistemic verification → pp3–4 relation laws and distinction between counterargument/counterexample → pp4–5 quantified object roles, virtual rephrasing and proexample.
**LS4:** counterargument is interpreted argument with all true premises, false conclusion, and same logical form as target. Counterexample is object defeating universal affirmative, not automatically counterargument. Proexample witnesses existential affirmative. Counterargumentation has self loops on witness arguments, transitivity, restricted symmetry only among witnesses; formal identity itself is equivalence. Minimal manipulation is heuristic, not unique nearest witness, repair policy or causal relevance. Distinguish argument invalidity from sentence falsity.
**LS2:** (1) Does false conclusion prove invalidity? No if premises not all true or model inadmissible. (2) Can one same-looking argument refute another? Only if verified form correspondence preserves validity across declared profile; independent local normalization may lose shared symbols. (3) Can failed search for counterexamples establish universal truth? No without complete coverage; known counterexample or proexample suffices one-sidedly. 
**LS8:** source Argument3 uses two prime/even, Argument4 substitutes one. At p=true,q=true and p=false,q=false respectively, p→(p∧q) true in both, q false in second; our propositional abstraction F20 preserves declared prime/even-prime decomposition, not full numerical proof. Actual natural-number example read on pp2–3; source Argument1/2 material conditional and nonzero/odd witness, 5/6 categorical containment both illustrate same-form principle. Source final p5 categorical claim that universals never proved by examples needs qualification for complete known finite domain; finite coverage plus all instances can establish universal truth, or no witness can establish existential falsity. Source p4 stipulative definition excludes literal universal-negative case; rephrasing preserves proposition only with checked witness mapping. Preserve source distinctions, don't silently universalize. Source examples and self-reference discussion not a general formal truth theory. No proof of F-preservation for arbitrary language or graph.
**LS9:** classical interpretation, actual premise truth and conclusion falsity, valid shared renaming or other declared form equivalence, admissible model and domain membership, exact target identity, independent receipt. Unobserved counterexample not known witness; finite search misses possible witnesses.
**Extraction:** MF-A-0035/36, prior MF-18-05 optimization deferred to S06. MF-A-0018 shared renaming candidate reused. No new empirical conclusions.

## 4. I1-R03 — LS2/4/5/8/9
**LS5:** interpreted number-theoretic language → definition of deduction/system → truth-preservation → consequence-preservation → implication and converse failure → induction example → normative conception of demonstration.
**LS4:** truth-preservation at intended interpretation quantifies every deduction with true premises; consequence-preservation quantifies contexts from which all premises follow, equivalently premise-to-conclusion entailment under same consequence relation. Standard all-model truth preservation already equals CP. Do not confuse author distinction with rejection of classical soundness. Domain-specific principles must be declared in theory; not all extra-logical rules are invalid relative to domain.
**LS2:** (1) Does correct conclusion in one model establish sound rule? No across broader model family. (2) Does CP imply TP in arbitrary intended model? Only if admissible model and same semantics. (3) Does induction example show PA induction invalid? No; pure first-order inference without induction principle fails, PA-relative consequence holds. 
**LS8:** full abstract explicitly states induction yields every number zero or successor from two tautological premises. It does not specify complete formula or counterstructure. Reconstruct L={0,S,=}, P(x)=x=0∨∃y x=S(y); P(0) valid, ∀x(P(x)→P(S(x))) valid by witness y=x. In structure D={0,1}, 0 denotes 0, S constant0, both premises true but P(1) false. F18 checks this exact finite structure. It is not a PA model; no claim about PA incompleteness. Author's tautological here logical validity, not merely propositional tautology. Abstract does not prove broader rule properties or demonstrate empirical applicability; normative exclusion of extra-logical rules not adopted as blanket engineering rule.
**LS9:** fixed interpretation versus declared admissible class, complete deduction-family quantification, aligned consequence semantics and appropriate reflexivity/cut; no inference from finite sample to unrestricted schema. Domain theory, side conditions and actual target correspondence independent.
**Extraction:** MF-A-0034, MF-A-0032 and0038. General proof qualification pending, later I2 limited positive Horn.

## 5. Frozen I1 research relation-kind/profile matrix
Freeze discriminators for I1 handoff only, not implementation specification. One finite classical propositional semantic reference profile V on up to four variables, full 16 valuations. Fixed intended valuation is a separate evaluation scope, not an alternative object logic. Finite subset K of V allowed with declared constraints; empty compatible set marked inconsistent/vacuous. Actual checked proof receipt separate from logical existence. No new calculus executed. Other relation kinds retained as explicit non-promotable placeholders, not selected semantics.

| Kind / family | Declared meaning | Minimum witness or guard | Not licensed by this relation alone |
|---|---|---|---|
| Material conditional | v⊨¬a∨b | exact valuation and operands | all-model consequence, cause |
| Semantic consequence | Γ⊨_K b | complete scoped model enumeration or sound independently checked proof; countermodel refutes | actual premise truth, unbounded generalization |
| Formal derivability | Γ⊢_R b | specified calculus, exact undischarged premises and checked derivation | truth if calculus/profile unqualified; actual proof from existence |
| Actual proof attempt | activity under profile, budget, target | proof artifact and scope-bound receipt; separate stop state | success from lack of failure, falsity from timeout |
| Enthymematic variant | base relation on Γ plus C | explicit C, provenance, applicability and truth status | silent context insertion, uniquely intended C |
| Factual variant | base relation with true antecedent (and explicitly relevant background for factual use) | premise truth/evidence and authority separate; B1 candidate gate | truth from mere implication or material truth |
| Formal generalized conditional | ∀x(a(x)→b(x)) under interpretation | domain/binding, coverage | existence of a witness, unrestricted validity |
| Relative / substitutional | all admissible uniform substitutions in declared family | fixed/varying symbols, category and side conditions | validity over untested larger family |
| Necessary/sufficient | a sufficient for b iff a⊨_K b; b necessary for a | direction, context and interpretation | converse or causal necessity |
| Explanatory ground | source's reason-why relation; semantics pending | declared future explanation profile | automatic inversion or composition as consequence |
| Ground of judgment | evidential basis; semantics pending | grounding and authority, scope | causal direction or truth solely from evidence |
| Counterargument / countermodel | verified witness to invalid argument under exact profile | admissibility, all premises true, false conclusion, form if transported | refutation from false conclusion alone or failed proof |
| Counterexample / proexample | object witness to false universal / true existential | subject membership and predicate falsity/truth, binding | argument invalidity without premise truth, exhaustive coverage |
| Quotation / mention | expression/act level distinct from assertion | identity and role | assertion or belief |
| Counterfactual / pragmatic / causal | distinct research relations; no semantics selected now | defer to specific task/profile | any generic implication calculus |

Transport rule: if Γ1∪{a} entails_K b and Γ2∪{b} entails_L c, under shared interpretation/aligned ambient model universe compose only on K∩L with both backgrounds; never union of model families by default. Within one profile classical cut holds, but arbitrary evidence→cause→consequence paths do not inherit it. Nonempty consistency for factual admission separate; classical explosion/vacuity not erased from semantics. For actual proof receipt, exact scope/profile/version, conclusion and premise IDs are conservative matching requirements; transfer from stronger proof assumptions only with independent semantic/proof certificate of sufficiency. A receipt for an inference other than advertised is refused, not evidence that advertised conclusion false. A checked proof from assumptions gives conditional result; current eligible evidence/authority from B1 needed for factual use. No global CWA or nonexplosive object calculus adopted.

Minimal research record fields: relation kind; ordered or grouped premise references; explicit background; conclusion; language/level; scope/model family; fixed/varying symbols and binding; occurrence/claim origin; checked artifact/receipt; search/coverage/currentness; separate B1 signed evidence and admission. Reuse S02 incidence representation as candidate carrier, not adoption. No duplicate graph/ledger. Proof trace representation and rule application reserved I2; code/science/LLM mapping I3 (reuse S09/S11). For science Ku=f alone does not establish invertibility; for audit an IMPORTS path is not a proof of runtime calls. Examples are analytic references, not fresh code findings.

## 6. Executed finite reference fixtures
20 outer cases exactly, first 12 core and 8 controls, max four propositional variables / 16 valuations per semantic example; finite successor and two-element object examples not additional valuation suites. Same-run hand-written reference evaluator and predeclared expected assertions; no independent third-party oracle or production solver. F08/F09/F15/F17 are operational/header/role distinction examples, not proof engine or causal model tests. F13 only example of uniform renaming, F14 scoped counterexample, F18 finite reconstructed structure, F20 combined same-form and scope discriminator; no exhaustive general relation algebra. All passed. Exact Boolean/set operations, deterministic. Script preserved for replay. 

| Fixture | Discriminator | Result |
|---|---|---|
| F01 | Material truth alone; p=false,q=false | PASS |
| F02 | Consequence and sufficient/necessary direction | PASS |
| F03 | Explicit context licenses conclusion | PASS |
| F04 | Joint sufficiency, neither premise alone sufficient | PASS |
| F05 | False premise, valid inference, no factual admission | PASS |
| F06 | True but unrelated consequent at intended valuation | PASS |
| F07 | Countermodel requires every premise true and conclusion false | PASS |
| F08 | Proof not returned versus cutoff; no negative witness | PASS |
| F09 | Verified receipt for wrong theorem or scope refused | PASS |
| F10 | Mixed relations do not inherit consequence composition | PASS |
| F11 | Vacuous consequence and nonvacuous factual gate | PASS |
| F12 | Missing background: exact support and trivial supplement | PASS |
| F13 | Uniform propositional renaming preserves whole argument | PASS |
| F14 | Independent local renaming destroys shared identity; relative scope | PASS |
| F15 | Use versus mention: same surface form, different acts/levels | PASS |
| F16 | Truth-presupposing variant and conditional self-implication | PASS |
| F17 | Ground-consequence versus ground-judgment direction | PASS |
| F18 | Fixed truth preservation vs full CP; finite induction counterstructure | PASS |
| F19 | Object witness, admissibility and incomplete coverage | PASS |
| F20 | Same-form counterargument and cross-scope cut | PASS |

```javascript
// Standalone I1 reference fixtures. Not production code, a proof calculus, or engine tests.
// Each finite model is a valuation of p,q,r,s, or a separately stated finite witness.
const ok=(x,m)=>{if(!x)throw Error(m)};
const V=Array.from({length:16},(_,i)=>({p:!!(i&1),q:!!(i&2),r:!!(i&4),s:!!(i&8)}));
const p=v=>v.p,q=v=>v.q,r=v=>v.r,s=v=>v.s;
const not=a=>v=>!a(v),and=(...as)=>v=>as.every(a=>a(v)),or=(...as)=>v=>as.some(a=>a(v)),imp=(a,b)=>v=>!a(v)||b(v);
const models=(K,G)=>K.filter(v=>G.every(g=>g(v)));
const bad=(K,G,c)=>models(K,G).filter(v=>!c(v));
const entails=(K,G,c)=>bad(K,G,c).length===0;
const material=(v,a,b)=>imp(a,b)(v);
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const subset=(A,B)=>A.every(x=>B.includes(x));
const claim={profile:"P",scope:"k",version:"v1",premises:["p","p->q"],conclusion:"q"};
const receipt={...claim,checked:true};
const receiptMatches=(a,b)=>a.checked===true&&["profile","scope","version","conclusion"].every(k=>a[k]===b[k])&&eq([...new Set(a.premises)].sort(),[...new Set(b.premises)].sort());
// Exact-header matching is a conservative special case, not a derivation checker.
const factual=(valid,nonempty,premiseChecks,authorized)=>valid&&nonempty&&premiseChecks.every(x=>x)&&authorized;
const tp=(M,D)=>D.every(d=>!d.G.every(g=>g(M))||d.c(M));
const cp=(K,D)=>D.every(d=>entails(K,d.G,d.c));
const cases=[
["F01","Material truth alone; p=false,q=false",()=>material(V[0],p,q)&&!entails(V,[p],q)&&bad(V,[p],q).length===4],
["F02","Consequence and sufficient/necessary direction",()=>entails(V,[and(p,q)],p)&&!entails(V,[p],and(p,q))],
["F03","Explicit context licenses conclusion",()=>entails(V,[p,imp(p,q)],q)&&!entails(V,[p],q)],
["F04","Joint sufficiency, neither premise alone sufficient",()=>entails(V,[p,q,imp(and(p,q),r)],r)&&!entails(V,[p,imp(and(p,q),r)],r)&&!entails(V,[q,imp(and(p,q),r)],r)],
["F05","False premise, valid inference, no factual admission",()=>entails(V,[and(p,q)],p)&&!and(p,q)(V[0])&&!factual(true,true,[false],true)],
["F06","True but unrelated consequent at intended valuation",()=>V[3].p&&V[3].q&&material(V[3],p,q)&&!entails(V,[p],q)],
["F07","Countermodel requires every premise true and conclusion false",()=>bad(V,[p,r],q).includes(V[5])&&!bad(V,[p,r],q).includes(V[1])&&bad(V,[p,r],q).length===2],
["F08","Proof not returned versus cutoff; no negative witness",()=>{const a={stop:"NOT_ATTEMPTED",checked:false},b={stop:"CUTOFF",checked:false};return entails(V,[p,p=>!p.p||p.q],q)&&a.stop!==b.stop&&![a,b].some(x=>x.checked)}],
["F09","Verified receipt for wrong theorem or scope refused",()=>receiptMatches(receipt,claim)&&!receiptMatches(receipt,{...claim,conclusion:"r"})&&!receiptMatches(receipt,{...claim,premises:["p"]})&&!receiptMatches(receipt,{...claim,version:"v2"})],
["F10","Mixed relations do not inherit consequence composition",()=>{const K=V.filter(v=>!v.q||v.r);const evidence=[["p","q"]];return evidence[0][0]==="p"&&entails(K,[q],r)&&!entails(K,[p],r)}],
["F11","Vacuous consequence and nonvacuous factual gate",()=>entails(V,[p,not(p)],r)&&models(V,[p,not(p)]).length===0&&!factual(true,false,[true,true],true)],
["F12","Missing background: exact support and trivial supplement",()=>{const P=[p],Pi=[p,imp(p,q)];return !Pi.every(a=>entails(V,P,a))&&Pi.every(a=>entails(V,[p,imp(p,q)],a))&&entails(V,[p,q],q)&&entails(V,[p,not(p)],q)&&models(V,[p,not(p)]).length===0}],
["F13","Uniform propositional renaming preserves whole argument",()=>entails(V,[p,imp(p,q)],q)===entails(V,[r,imp(r,s)],s)&&bad(V,[p],q).length===bad(V,[r],s).length],
["F14","Independent local renaming destroys shared identity; relative scope",()=>{const fixed=V.filter(v=>!v.q);const small=V.filter(v=>!v.p&&!v.q);return entails(V,[p],p)&&!entails(V,[p],q)&&entails(small,[p],q)&&!entails(fixed,[p],q)}],
["F15","Use versus mention: same surface form, different acts/levels",()=>{const a={text:"p implies q",role:"mention",level:"meta"},b={...a,role:"assert",level:"object"};return a.text===b.text&&!eq(a,b)&&[a,b].filter(x=>x.role==="assert").length===1}],
["F16","Truth-presupposing variant and conditional self-implication",()=>material(V[0],p,p)&&entails(V,[p],p)&&!(V[0].p&&entails(V,[p],p))&&!factual(true,true,[true],false)],
["F17","Ground-consequence versus ground-judgment direction",()=>{const a={kind:"explanation",from:"heat",to:"reading"},b={kind:"evidence",from:"reading",to:"heat"};return a.from===b.to&&a.to===b.from&&a.kind!==b.kind}],
["F18","Fixed truth preservation vs full CP; finite induction counterstructure",()=>{const D=[{G:[imp(p,p)],c:q}];const P=x=>x===0||[0,1].some(y=>x===0);const domain=[0,1],S=x=>0;return tp(V[2],D)&&!cp(V,D)&&bad(V,D[0].G,q).length===8&&P(0)&&domain.every(x=>!P(x)||P(S(x)))&&!domain.every(P)}],
["F19","Object witness, admissibility and incomplete coverage",()=>{const U=[0,1],P=x=>x===0;const observed=[0];return observed.every(P)&&!U.every(P)&&U.includes(1)&&!P(1)&&!bad(V,[p],q).includes(V[0])}],
["F20","Same-form counterargument and cross-scope cut",()=>{const G=[imp(p,and(p,q))],c=q;const a=V[3],w=V[0];const F=(u,v)=>u.form===v.form;const witness=x=>G.every(g=>g(x.v))&&!c(x.v);const A={form:"f",v:a},W={form:"f",v:w},X={form:"g",v:w};const C=(u,v)=>witness(u)&&F(u,v);const K=[V[3],V[7]],L=[V[1],V[7]];const I=K.filter(v=>L.includes(v));return C(W,A)&&C(W,W)&&!C(A,W)&&!C(W,X)&&entails(K,[p],q)&&entails(L,[q],r)&&I.length===1&&entails(I,[p],r)&&!entails([...new Set([...K,...L])],[p],r)}]
];
const results=cases.map(([id,name,test])=>({id,name,pass:test()}));ok(results.every(x=>x.pass),"fixture failure");

console.log(results);
```

## 7. MF delta, deferrals and stop
[Active mathematical candidates](primary-examination/MF-formal-candidates.md) revision 5, adds MF-A-0031..0038, all PENDING (38 total), retains 452 legacy groups and 30 previous atomics. Scoped statements/witnesses with assumptions, preliminary proofs or formalization problems, provenance, dependencies and correspondence obligations. No quota-driven duplication of every implication sense: legacy groups remain preserved, active candidates specialize high-value obligations. No new independent proof qualification; no author theorem novelty claim. CRB-003/MRB-001/005/010 updated checkpoint: general causal, pragmatic and counterfactual semantics, historical logical-metatheorem adjudication, unrestricted quantification/substitution, exhaustive query/dependency proofs deferred; necessary finite I2 proof authority not waived. No new package, official OI or implementation.
**ACCEPTED_WITHIN_SCOPE**: three R5 sources at documented depths, all five LS modes, typed matrix and twenty finite illustrative checks, eight active mathematical records and explicit residuals. Original U01/U07 mounted bytes unavailable; exact Library content inspected, no rehash or edition collation. U07 abstract-level limitation retained, external historical claims not independently adjudicated. Next S03/I2 under approved R5 order on owner continuation only; S03-I annex not fully closed until I2 and I3. No implementation/S00. Stop here.
