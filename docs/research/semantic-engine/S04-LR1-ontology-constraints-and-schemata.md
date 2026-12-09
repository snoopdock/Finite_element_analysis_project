# S04-LR1 — Ontologies, constraints and schemata: interpretation, validation and source authority

**Date:** 2026-12-09. **Disposition:** ACCEPTED_WITHIN_SCOPE — research only. Owner authorized R5 S04, LS2/4/5/8/9, bounded corpus and progressive MF extraction. Pinned main 183b63182c413e189705626fab7bbc9d704648cd; read-only stage1 bcd8c3a6aae4ca2124458e681063a1265962b212. No implementation, new ontology dependency, graph backend, policy, workflow, official OI disposition or S00 acceptance. S07 not started.

## 1. Source selection and evidence manifest
Use R5/Source-register final core U05, OWL 2 Direct Semantics, SHACL (3 sources). Earlier Bonifati et al. item in S04 initial packet is reference only, not additional selected paper. ScholarGPT OpenAlex queries 2026-12-09: "John Corcoran Schema Stanford Encyclopedia Philosophy" (first 5 of reported 117); "OWL 2 Web Ontology Language Direct Semantics Motik Patel Schneider Parsia 2012" (first 5 of 552); "Shapes Constraint Language SHACL Knublauch Kontokostas 2017" (first 5 of 596). No exact core match among returned top five; related articles not substituted or selected. Counts service-reported, not screened unique studies. Reopen exact Library source and dated primary HTML specifications. Scholarly metadata search not full text. No external edition byte collation.

| Source | Bibliography | Actual source scope |
|---|---|---|
| S04-R01 | John Corcoran, Schema, Stanford Encyclopedia of Philosophy, substantive revision 2 Aug 2016, [Fall 2016 archive](https://plato.stanford.edu/archives/fall2016/entries/schema/), U05 [PE-03](primary-examination/PE-03-U05-schema.md). | Exact Library Schema Stanford.docx, 47536 bytes reported; direct retrieved §§1–2, selected §§3–4. Extraction duplicates formulas and corrupts glyphs; compare archive §1 wording and notation, not byte collation. No new digest, local DOCX or page rendering. Prior PE-03 retained. |
| S04-R02 | Boris Motik, Peter F. Patel-Schneider, Bernardo Cuenca Grau (eds.), OWL 2 Web Ontology Language Direct Semantics (Second Edition), W3C Recommendation 11 Dec 2012, [dated text](https://www.w3.org/TR/2012/REC-owl2-direct-semantics-20121211/). | HTML introduction, §2.2.3 Table4, §2.3.1–2 Table5/6, §2.5 inference problems. Selected definitions, no full SROIQ proof, datatype or conformance study. |
| S04-R03 | Shapes Constraint Language (SHACL), W3C Recommendation 20 July 2017, [dated text](https://www.w3.org/TR/2017/REC-shacl-20170720/). | HTML abstract/contents, §1.5 entailment, §2.1.1 component/parameter, §§3.4.1–3.5 failure/recursion/conformance, §4.2 min/max, §4.8.1 closed/ignored properties and Appendix D value-type excerpts. No entire specification or actual processor execution. |

## 2. S04-R01 — LS2/4/5/8/9
**LS5:** definition (template and side condition) → sentence/subsentential/argument-text examples → uses in axioms and inference, induction and truth → ontological distinctions and history (selected context).
**LS4:** A schema specifies admissible syntactic instances by template and side condition including target language. Metalinguistic placeholders differ from object-language variables ranging over a domain. A repeated placeholder requires uniform replacement; first-order induction schema differs from second-order quantified sentence. Template identity differs from instance-set equality. An axiom schema can be viewed as zero-premise argument-text schema.
**LS2:** (1) Does matching the visible template establish instance membership? No; side conditions and repeated replacement matter. (2) Does syntactic substitution always preserve meaning? No; free-for/capture side condition is required. (3) Does a schema instance independently establish factual truth? No; the schema might generate candidate argument texts, and premise truth and rule validity need verification.
**LS8:** §1 explicitly distinguishes template/side condition and object-variable/placeholder. §2's modus ponens and free-for condition motivate F01–F04; F04 is our two-object counterexample, not author's example. Text's first-order/second-order induction distinction is not independently re-proved, and §3 ontological commitments not adopted. Corrupted duplicated DOCX mathematical notation retained as extraction limit, not claimed author error. T-schema is adequacy condition, not source verification.
**LS9:** specified grammar, metavariable sort, uniform bindings, target language, side conditions, binding/capture and interpretation; admissibility separate from actual source truth. Infinite instance set not enumerated by finite toy.
**Extraction:** MF-A-0047/48, prior MF-A-0011/0018/0032 remain relevant.

## 3. S04-R02 — LS2/4/5/8/9
**LS5:** vocabulary and interpretation → class expressions and axiom satisfaction → model/inference problems; targeted Tables4–6 and §2.5.
**LS4:** existential and universal restrictions differ; class inclusion, disjointness and property domain/range are semantic axioms. Functionality requires equality of denoted fillers, not unique lexical name. Cardinality counts distinct domain objects. Consistency requires a model; entailment quantifies all models; instance checking, class satisfiability and subsumption distinct. This is model theory, not a validation policy over explicit records.
**LS2:** (1) Does existential entailment identify the owner? No; model may satisfy existence through an unnamed object. (2) Does absent asserted type violate domain/range? Not necessarily; axioms imply types. (3) Do two differently named fillers violate functionality? Not necessarily absent explicit difference or other constraints.
**LS8:** Table4 existential/universal/cardinality definitions and Table6 domain/range/functionality support finite witnesses in §5 and F05–F11. Universal restriction holds for no successors; not existence. Disjoint classes both asserted on same object imply no model. Empty model family cannot establish authorized factual claim. F10 maps two identifiers to one denotation, a counterexample to unique-name transfer, not full OWL reasoning. §2.5 entailment is not closed-world lookup; no unbounded model enumeration. Do not equate OWL consistency with source completeness or adopt all description logic constructs.
**LS9:** fixed vocabulary, datatype map, interpretation, class/property meanings, no implicit domain/unique-name closure, ontology consistency, declared profile. Model witness not externally identified entity.
**Extraction:** MF-A-0049/50/51; related MF-A-0001/0012/0036/0045.

## 4. S04-R03 — LS2/4/5/8/9
**LS5:** shapes and constraint parameters → targets, focus and paths → validation, failure and report → component-specific conditions. Selected §1.5, §2.1.1, §3 and cardinality/closed shape definitions.
**LS4:** data graph, shapes graph, focus, path and value nodes, result and failure distinct. Min/max count compare set of value nodes under selected graph/query regime. Closed shape restricts allowed outgoing predicates, not truth of every absent predicate. Entailment can be supported optionally; required unsupported regime signals failure. Recursion not defined by 2017 recommendation; processor may reject. Validation is not a general ontology satisfiability checker.
**LS2:** (1) Does conformance imply real-world truth? No; scope and grounding separate. (2) Does a missing required value show false existential in ontology? No; it can be a graph violation even while existence is entailed. (3) Does resource failure/unsupported regime produce conformance? No; retain failure distinctly, never pass from empty partial report.
**LS8:** §1.5 full RDFS inferencing not required, requested supported entailments available to validation; unsupported requested regime must signal failure. §3.4.1–3 distinguishes failures, ill-formed shape (undefined result, SHOULD fail) and undefined recursive semantics. §3.5 conformance requires empty results and no failure. §4.2 counts value nodes, not edge occurrences; §4.8.1 closed with ignored predicates permits specified exceptions. Our vocabulary refusal is a local policy, not SHACL rule that all unknown terms invalid. Our explicit type presence check differs from SHACL class's defined instance relation, which can include subclass traversal. Prior S03 suspected recursive-paper Table3 extraction discrepancy not re-adjudicated; F16 checks mathematical interval candidate MF-A-0046 under independent completions, not a correction of SHACL normative text.
**LS9:** fixed supported constraints, well-formed graph and shapes, targets and value-node identity, chosen enrichment, complete evaluation and no failure. Domain-level validation additionally needs scope and source correspondence. No global CWA, no arbitrary recursive SHACL, no actual processor or standard compliance claim.
**Extraction:** MF-A-0051..0054; MF-A-0046 retained and illustrated.

## 5. Bounded two-pilot vocabulary and obligation contract
One vocabulary per pilot, software-v1 and science-v1, over a neutral shared research meta-contract. Not proposed production schema or adopted ontology. Each profile declares type names, directed predicate signature, its interpretation, target/focus, min/max count constraint, explicit graph evaluation without inference enrichment, version and unsupported constructs. Record occurrence ID, graph snapshot and source witness separately from graph value ID. No existential generation, unknown-term coercion, automatic co-reference, arbitrary recursion, full OWL/SHACL, external reasoner or dependency. Two toy profile examples:
| Field | Software-v1 | Science-v1 |
|---|---|---|
| Type inventory | Artifact, Owner | Equation, Theory |
| Relation | ownedBy(Artifact,Owner), responsible-owner relation | interpretedIn(Equation,Theory), theory reference |
| Hypothetical ontology | Artifact⊑∃ownedBy.Owner; domain Artifact/range Owner; optional disjointness/functionality only in explicit countercases | relation domain Equation/range Theory; existence only if stipulated, not inferred from syntax |
| Data constraint | selected focus has ≥1 distinct recorded owner ID | selected focus has exactly1 distinct recorded theory ID |
| Authority | source snapshot, role/ownership evidence, completeness certificate when needed | source occurrence, theory, bindings, units, evidence for evaluated mathematical relation |
| Versioning | same graph under hypothetical tightened count rule demonstrates incompatible migration | same neutral fields but different declared meanings, no cross-profile substitution |

Toy script validates declared IDs/types/predicate/reference membership, explicit selected focus and count; it does not enforce domain/range through type presence in syntax checker. Domain/range are separate ontology implications. Missing explicit type can fail a separately selected explicit type requirement; F08 demonstrates absence, not execution of actual type validator. General schema definition, full RDF terms/SHACL paths and qualified cardinality out of scope. Unknown term refused by local declared profile, not universal invalidity. Version v2 in F14 is hypothetical incompatible version, not additional selected vocabulary; no migration performed. For exact source transfer require identity and operation correspondence. Incomplete source may yield graph DATA_VIOLATION but no domain violation. One-sided witnesses may justify specific monotone tests without full coverage; conservative pilot gate deliberately requires complete scope for its candidate violation route, not a universal necessary condition. 
Separate axes: (i) schema syntax/instantiation accepted or invalid/unsupported; (ii) ontology satisfiable/inconsistent/unknown, query entailed/not entailed/unknown under profile; (iii) validation conforms/data violation/failure/unsupported, actual stop and coverage; (iv) independent external source evidence and decision authority. Never collapse ontology inconsistency into source violation, nor conforming graph into truth. Actual model witness is hypothetical unless separately grounded; no source entity fabrication.
Mathematical examples: T={Artifact(a), Artifact⊑∃ownedBy.Owner, Owner(b)} entails existence but permits unnamed witness d distinct from b. Same graph has no ownedBy triples: data minCount fails. Two owner IDs b,c could denote same object, satisfying functionality while graph maxCount1 fails. Count inequality |denotations|≤|distinct term IDs|≤|occurrences|; distinctness conditions explicit. Cardinality interval for independent completions L⊆X⊆U: at least n true iff |L|≥n, false iff |U|<n, else unknown (MF-A-0046). F16 four examples incl exact empty diagonal, no new exhaustive campaign. Exact migration criterion C=C'∘m; preserving structure alone insufficient if constraints changed. Equation 2u=2 with u=0 vs1 yields distinct truth under same theory-link graph unless binding evidence retained. These are our scoped reconstructions, not source theorems attributed verbatim.
Repository read-only correspondence: stage1 bcd8c3a6aae4ca2124458e681063a1265962b212; actual canonical graph model excerpt blob b174b838bec42b8a34f721afc0b52ee8824dd975 retains open vocabulary, nodes/edges and metadata. No schema engine/caller census or conformance established. AE-46 backlog blob 7e9a4f564a163608eeee5f410e2882fcc85c2b5d R4.04 local closure, R4.08 ontology/validation distinction, GLB-OI-23 witness authority; ADR-036 blob 8156c62b7e20c43623c876ca4e611255eb1d7232 requires observation→obligation→verifier→receipt→rule→finding. Align research responsibilities without introducing a competing graph carrier or policy. Note 001/006 frozen meta-contract inspiration inherited from packet, not fresh full note review. S00 later verifies actual implementations and consumers.

## 6. Executed finite reference checks
Exactly 16 outer fixtures within existing cap. Deterministic Boolean/set checks, finite subsets of two possible witness objects and four interval examples; same-task authored expected assertions; no general model solver, schema matcher, reasoner, SHACL engine or independent third-party oracle. F04 compares explicit original/captured/renamed evaluations. F05/F06 use restricted example models; mathematical existential entailment argued analytically; F08/F09 simple stipulated type/disjointness calculations, not generic ontology checker. F10 explicit denotation maps, F12 stipulated certificate, F16 completion enumeration separate from cardinality formula. No production tests, runtime/CI or general verification. All 16 pass.
| ID | Discriminator | Result |
|---|---|---|
| F01 | Consistent repeated substitution in modus ponens | PASS |
| F02 | Independent repeated replacement rejected | PASS |
| F03 | Same template with different side conditions; invalid syntactic category | PASS |
| F04 | Capture changes satisfaction; fresh renaming preserves free occurrence | PASS |
| F05 | Absent owner: ontology existential versus explicit data minCount | PASS |
| F06 | Unnamed witness does not force any named owner | PASS |
| F07 | Universal range restriction can hold vacuously; not existence | PASS |
| F08 | Domain/range infer types, not missing-type validation | PASS |
| F09 | Declared disjoint types inconsistent when same object in both | PASS |
| F10 | Functionality may identify names; graph value count differs | PASS |
| F11 | Parallel edge occurrences are not distinct values | PASS |
| F12 | Missing data with open source scope versus certified local coverage | PASS |
| F13 | Unknown vocabulary term refused only by selected profile | PASS |
| F14 | Incompatible migration: same data, changed count constraint; version bound | PASS |
| F15 | Science vocabulary, structural conformance not equation truth | PASS |
| F16 | Finite cardinality interval: true, false, unknown, exact false diagonal | PASS |

```javascript
// S04 bounded research reference; no repository imports or OWL/SHACL engine.
// All data, authority flags and vocabulary examples are hypothetical.
const ok=(b,m)=>{if(!b)throw Error(m)};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const uniq=a=>[...new Set(a)].sort();
const subsets=a=>Array.from({length:2**a.length},(_,i)=>a.filter((_,j)=>i&(1<<j)));
// Schema: sentence atoms p,q,r, and exact shared metavariable slots.
const mp=(a,b,c,d)=>[a,b,c,d].every(x=>["p","q","r"].includes(x))&&a===b&&c===d;
const D=[0,1],rel=(x,y)=>x===y;
const V={software:{id:"software-v1",types:["Artifact","Owner"],pred:"ownedBy",from:"Artifact",to:"Owner"},
 science:{id:"science-v1",types:["Equation","Theory"],pred:"interpretedIn",from:"Equation",to:"Theory"}};
const record=(v,types,edges=[],extra={})=>({version:v.id,types,edges,...extra});
const syntax=(v,g)=>g.version===v.id&&Object.values(g.types).every(ts=>ts.every(t=>v.types.includes(t)))&&g.edges.every(e=>e.length===3&&e[0] in g.types&&e[2] in g.types&&e[1]===v.pred);
// For a fixed explicit focus, count DISTINCT stored value IDs, not edges.
const shape=(v,g,x,min=1,max=Infinity)=>{
 if(!syntax(v,g)||!(x in g.types))return "UNSUPPORTED";
 const k=uniq(g.edges.filter(e=>e[0]===x&&e[1]===v.pred).map(e=>e[2])).length;
 return k>=min&&k<=max?"CONFORMS":"DATA_VIOLATION";
};
const values=(v,g,x)=>uniq(g.edges.filter(e=>e[0]===x&&e[1]===v.pred).map(e=>e[2]));
const admit=(status,cert)=>status==="DATA_VIOLATION"&&cert.complete&&cert.current&&cert.authorized&&cert.correspondence?"CANDIDATE_DOMAIN_CHECK":"HOLD";
const w=V.software,s=V.science;
const missing=record(w,{a:["Artifact"],b:["Owner"]});
const present=record(w,{a:["Artifact"],b:["Owner"]},[["a","ownedBy","b"]]);
const sci=record(s,{e:["Equation"],t:["Theory"]},[["e","interpretedIn","t"]]);
// Exact finite illustrative model universe: 3 objects, a=0, b=1,
// third object 2 need not be named. Owner extension {1,2}; outgoing values subset.
const models=subsets([1,2]).map(owners=>({owners})).filter(m=>m.owners.length>0);
const interval=(L,U,n)=>L.length>=n?"TRUE":U.length<n?"FALSE":"UNKNOWN";
const intervalOracle=(L,U,n)=>{const cs=subsets(U).filter(X=>L.every(x=>X.includes(x)));const vs=cs.map(X=>X.length>=n);return vs.every(Boolean)?"TRUE":vs.every(x=>!x)?"FALSE":"UNKNOWN"};
const cases=[
["F01","Consistent repeated substitution in modus ponens",()=>mp("p","p","q","q")],
["F02","Independent repeated replacement rejected",()=>!mp("p","r","q","q")],
["F03","Same template with different side conditions; invalid syntactic category",()=>{const a=x=>["p","q"].includes(x),b=x=>x==="p";return a("q")&&!b("q")&&!mp("p","p","1","1")}],
["F04","Capture changes satisfaction; fresh renaming preserves free occurrence",()=>{const g={y:0};const original=D.every(y=>rel(g.y,y)),unsafe=D.every(y=>rel(y,y)),renamed=D.every(z=>rel(g.y,z));return original===renamed&&!original&&unsafe}],
["F05","Absent owner: ontology existential versus explicit data minCount",()=>syntax(w,missing)&&shape(w,missing,"a")==="DATA_VIOLATION"&&models.every(m=>m.owners.length>=1)],
["F06","Unnamed witness does not force any named owner",()=>models.some(m=>eq(m.owners,[2]))&&!models.every(m=>m.owners.includes(1))&&models.every(m=>m.owners.some(y=>[1,2].includes(y)))],
["F07","Universal range restriction can hold vacuously; not existence",()=>[].every(x=>[1,2].includes(x))&&![].some(x=>[1,2].includes(x))],
["F08","Domain/range infer types, not missing-type validation",()=>{const g=record(w,{a:[],b:[]},[["a","ownedBy","b"]]);const inferred={a:[w.from],b:[w.to]};return syntax(w,g)&&shape(w,g,"a")==="CONFORMS"&&g.types.a.length===0&&inferred.a[0]==="Artifact"&&inferred.b[0]==="Owner"}],
["F09","Declared disjoint types inconsistent when same object in both",()=>{const g=record(w,{a:["Artifact","Owner"]});return syntax(w,g)&&g.types.a.includes("Artifact")&&g.types.a.includes("Owner")&&![false,true].some(x=>x&&!x)}],
["F10","Functionality may identify names; graph value count differs",()=>{const g=record(w,{a:["Artifact"],b:["Owner"],c:["Owner"]},[["a","ownedBy","b"],["a","ownedBy","c"]]);const sameObject={b:1,c:1},distinct={b:1,c:2};return shape(w,g,"a",0,1)==="DATA_VIOLATION"&&new Set(Object.values(sameObject)).size===1&&new Set(Object.values(distinct)).size===2}],
["F11","Parallel edge occurrences are not distinct values",()=>{const g={...present,edges:[...present.edges,...present.edges]};return g.edges.length===2&&shape(w,g,"a",1,1)==="CONFORMS"&&values(w,g,"a").length===1}],
["F12","Missing data with open source scope versus certified local coverage",()=>{const c={complete:false,current:true,authorized:true,correspondence:true};const r=shape(w,missing,"a");return r==="DATA_VIOLATION"&&admit(r,c)==="HOLD"&&admit(r,{...c,complete:true})==="CANDIDATE_DOMAIN_CHECK"&&admit(r,{...c,complete:true,current:false})==="HOLD"}],
["F13","Unknown vocabulary term refused only by selected profile",()=>shape(w,{...present,edges:[["a","unregistered","b"]]},"a")==="UNSUPPORTED"],
["F14","Incompatible migration: same data, changed count constraint; version bound",()=>shape(w,present,"a",1,1)==="CONFORMS"&&shape(w,present,"a",2,2)==="DATA_VIOLATION"&&shape(w,{...present,version:"software-v2"},"a")==="UNSUPPORTED"],
["F15","Science vocabulary, structural conformance not equation truth",()=>shape(s,sci,"e",1,1)==="CONFORMS"&&shape(w,sci,"e")==="UNSUPPORTED"&&[0,1].map(u=>2*u===2).join(",")==="false,true"],
["F16","Finite cardinality interval: true, false, unknown, exact false diagonal",()=>[[["x"],["x","y"],1],[[],[],1],[[],["x"],1],[["x"],["x","y"],2]].every(([L,U,n])=>interval(L,U,n)===intervalOracle(L,U,n))&&interval([],[],1)==="FALSE"&&interval([],["x"],1)==="UNKNOWN"]
];
const results=cases.map(([id,name,test])=>({id,name,pass:test()}));ok(results.every(x=>x.pass),"fixture failure");

console.log(results);
```

## 7. MF delta, deferrals and stop
[Active MF candidate register](primary-examination/MF-formal-candidates.md) revision 7 adds MF-A-0047..0054 (54 total, all PENDING). Original 452 groups and 46 prior atomics preserved. New records include explicit assumptions, source locator, statement/problem, argument/witness, proposed relations and qualification/correspondence obligations. MF-A-0046 reused without duplicate; no independent qualification, no numerical confidence or full ontology selected. CRB-002/MRB-001/006/010 updated checkpoint for unrestricted ontology alignment, quantified metatheorems, recursive validation and comprehensive migration/equivalence; no new package. Required scoped source and mathematical correspondence not waived.
**ACCEPTED_WITHIN_SCOPE**: three R5 sources reviewed at targeted depth using all five modes; two tiny versioned vocabulary sketches; 16 checks, eight candidate records, documented limitations and backlogs. U05 raw bytes not reopened locally, direct original Library excerpts and SEP archive consulted; no whole-source or external edition collation. W3C specifications targeted, not exhaustive. Actual source/engine behavior and policy admission remain unverified. Next S07 on owner continuation, then B2 and B3 as approved R5 sequence. No implementation/S00 or official OI change. Stop here.
