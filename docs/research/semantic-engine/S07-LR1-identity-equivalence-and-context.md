# S07-LR1 — Semantic identity, equivalence and context: substitutability and quotient boundaries

**Date:** 2026-12-09. **Disposition:** ACCEPTED_WITHIN_SCOPE — bounded research only. Owner authorized R5 S07, ScholarGPT LS2/4/5/8/9 and progressive MF extraction. Pinned main a12422d1ad20a2e15913012d58e760813489bfd5; read-only stage1 bcd8c3a6aae4ca2124458e681063a1265962b212. No implementation, graph/backend/dependency, official OI disposition, S00 acceptance, actual identity migration or B2 activation.

## 1. Selection and evidence manifest
Retain three R5 core publications, no extra mandatory reading. ScholarGPT OpenAlex queries 2026-12-09: "Halpin Hayes McCusker McGuinness Thompson When owl sameAs Isn't the Same An Analysis of Identity in Linked Data" (first 5 of reported 118, related not exact); "John Corcoran Meanings of Form 2008" (first 5 of 9748, related not exact); "OWL 2 Direct Semantics Motik Patel Schneider Cuenca Grau 2012" (first 5 of 291, related not exact). Exact lookups: DOI 10.1007/978-3-642-17746-0_20 resolves W1913703133, 2010 pp305–320, no OA location in returned record; W2098267354 returns 2008 Manuscrito 31(1),223–266, DOI null, publisher PDF link. Direct W3C normative HTML used. Counts not screened studies. U15/U16/U03/U22 remain targeted historical reference anchors, not reopened as extra core. No broad survey or newer standards conformance.

| Source | Bibliography | Actual source scope |
|---|---|---|
| S07-R01 | John Corcoran (2008), Meanings of Form, Manuscrito 31(1),223–266; [PE-13](primary-examination/PE-13-U04-meanings-of-form.md); [publisher record](https://periodicos.sbu.unicamp.br/ojs/index.php/manuscrito/article/view/8642104). | Exact mounted CORMOF.1.pdf, 164089 bytes, SHA256 3de64f0d408aa94d8ea261dd464ee8fff731b9f6a01b4953751fc07ec2e201a6 matches U04/PE-13. Layout text extracted; targeted introduction, pp242–248,259–261; rendered printed pp248,260 at 1300px, both inspected. Prior complete PE reused, not full fresh reread or external byte collation. |
| S07-R02 | Harry Halpin, Patrick J. Hayes, James P. McCusker, Deborah L. McGuinness, Henry S. Thompson (2010), When owl:sameAs Isn't the Same: An Analysis of Identity in Linked Data, ISWC 2010, LNCS6496,305–320, [DOI](https://doi.org/10.1007/978-3-642-17746-0_20), [Edinburgh record](https://www.research.ed.ac.uk/en/publications/when-owlsameas-isnt-the-same-an-analysis-of-identity-in-linked-da/). | Exact five-author paper text via [PDF copy](https://scispace.com/pdf/when-owl-sameas-isn-t-the-same-an-analysis-of-identity-in-2aot79sx37.pdf), extracted abstract, §§1–7 incl Tables1–3 and Fig1 descriptions. Screenshot physical index1 failed. No visual collation, hash, raw rating matrix, replication or published-byte verification. Distinct from two-author workshop predecessor, not substituted. RPI record provides ACM-style alternative identifier 10.5555/1940281.1940302; use publisher DOI above. |
| S07-R03 | Boris Motik, Peter F. Patel-Schneider, Bernardo Cuenca Grau (eds.), OWL 2 Direct Semantics, W3C Recommendation 11 Dec 2012, [dated text](https://www.w3.org/TR/2012/REC-owl2-direct-semantics-20121211/). | Direct HTML introduction, vocabulary, §2.3.5 Table9 keys and §2.3.6 Table10 assertions reopened; S04 prior scope reused. No full DL proof, implementation or standards conformance. |

## 2. S07-R01 — LS2/4/5/8/9
**LS5:** terminology and alternative constituent format → conceptualization versus ambiguity (pp242–246) → Buffalo logical-form usage (pp246–249) → other uses incl model/deductive structure and type/token (pp259–261).
**LS4:** uniform category-preserving one-one replacement of content words fixes logical vocabulary and shared relationships; whole argument rather than each component determines form; model isomorphism preserves distinguished structure; syntactic type differs from concrete token. Conceptualizing a proposition differently differs from assigning meanings to an ambiguous sentence. Same form does not mean identical proposition, actual-world truth, source occurrence or all operations preserved.
**LS2:** (1) Does same print establish same meaning? No, pp244–245 distinguish narrow/broad negation and interpretation. (2) Does local form equality preserve whole argument? No, p248 examples verify the distinction; reuse MF-A-0018 rather than duplicate. (3) Does unlabeled graph isomorphism establish interchangeability? No, p260 requires corresponding distinguished entities; declare operation and interpretation.
**LS8:** rendered p248 confirms premise/conclusion arrangement counterexamples, p260 confirms distinguished structure and type/token distinction. Our binding-tree example F01/F02 is restricted reconstruction, not original algorithm. Do not infer universal semantic equivalence from category renaming; validity transported across aligned all-model semantics only. Chateaubriand's originals not reexamined. Source historical/ontological positions remain attributed.
**LS9:** chosen interpreted language, logical/content distinction, coherent bijection and fixed/varying symbol roles, binding and context; preservation of distinguished structure only relative to selected operation family. Source form classification not a software identity scheme.
**Extraction:** MF-A-0055/57/60/61/62, with prior MF-A-0004/0018/0047/0048 retained.

## 3. S07-R02 — LS2/4/5/8/9
**LS5:** philosophical identity → strict sameAs and misuse → opacity, claims, matching/similarity/relatedness → similarity ontology and proposed property-specific inference → small historical empirical rating study → conclusions and future work.
**LS4:** strict identity of denotations, reference/description, claimed identity, context-dependent matching, weaker resemblance, relation properties (reflexive, symmetric, transitive) distinct from substitutivity. Non-symmetric need not be asymmetric; absence of axiom differs from negative axiom. Subproperty inclusion can inherit universal reflexivity; a relation containing reflexive relation on same domain cannot be irreflexive. No blanket adoption of proposed SO classes or closure.
**LS2:** (1) Is agreement on finitely many properties proof of strict identity? No, limited observations underdetermine identity; need independently established criterion. (2) Can contextual matching be transitively merged? No without common scoped equivalence/congruence; F08 tolerance witness. (3) Does empirical agreement establish correct identity? No; annotation reliability, source truth, sample representativeness and operational semantics are distinct.
**LS8:** extracted §2 formula P(x)∧P(y)→x=y (called substitutivity) is not valid for arbitrary P; take D={0,1}, P=D, x=0,y=1. Standard extensional substitutivity is x=y⇒(P(x)↔P(y)), for fixed interpretation and extensional predicate; unrestricted second-order indiscernibility requires quantification over adequate predicate family, not a single P. Extracted preceding formula also has potentially misleading quantifier scope. Screenshot failed, so conditional formula discrepancy not confirmed printed error. Source §4.2 sodium/neutron example contains questionable scientific wording; not used as scientific fact or researched beyond scope. §5.1 proposed value-sharing implication needs declared uniqueness or cross-value alignment; shared multivalued property does not imply all values equal (e.g. same person has distinct children). §5 hierarchy text and Fig1 description disagree on related/claimsRelated inclusion direction; visual unverified, no adoption of hierarchy. Source §6 reports 58,691,520 triples initially, weighted sample about500 after exclusions and downweighting, 250 successfully retrieved cases judged by three authors. Table2 rows by rater sum to 250 each; collapsed counts [[73,60,117],[132,48,70],[181,50,19]], totals [386,158,206] of 750 ratings, proportions 51.47, 21.07, 27.47%. This is arithmetic on reported marginals, not fresh experiment; reported κ .158 and .319 after category collapse cannot be reproduced from marginals alone without joint item-level ratings and exact estimator. Rater variability and post-hoc grouping, exclusions and retrieval selection prevent extrapolating percentages to all Linked Data, current data or repo. Unknown/not-related collapse used for study reporting only; not our epistemic policy. Reported “majority” qualified: 386/750 identical ratings, not 386 independent items or proven correct links. No new empirical benchmark.
**LS9:** fixed source descriptions, identity criteria and interpretation; relation-level properties and permissible substituted predicates declared separately. Claim authority separate from denotational equality; no general inference across opaque contexts, versions or scopes. Human-rater classifications do not establish mathematical identity. 
**Extraction:** MF-A-0056/58/60/61, prior MF-A-0024/0051. Numerical similarity/uncertainty deferred.

## 4. S07-R03 — LS2/4/5/8/9
**LS5:** vocabulary and interpretation → class/property semantics → satisfaction of keys and assertions → models and inference problems.
**LS4:** SameIndividual means equal denotations; DifferentIndividuals pairwise distinct denotations; distinct names do not enforce distinct objects. Annotations ignored by Direct Semantics (§1), so occurrence origin and authority not carried automatically by ontology inference. HasKey applies under defined class and NAMED conditions, shared values for each listed property (named object fillers); not raw string key uniqueness, not general SQL uniqueness/totality.
**LS2:** (1) Do unique graph keys force distinct denotations? No. (2) Does missing equality entail inequality? No; distinctness requires explicit constraint or derivation in selected theory. (3) Does equality prove same source evidence or license textual substitution inside quotations/opaque commitments? No; Direct Semantics extensional assertions preserve denotation, not provenance or metalinguistic reference.
**LS8:** Table10 confirms same/different individual conditions and object assertions evaluated on denotations; Table9's shared-value/NAMED qualifiers verified. F09/F10 use 27 finite maps for pure equality/disequality examples, not OWL reasoner, keys or all possible DL axioms. Pure fragment consistency/negative query result relies on unrestricted domain and no other constraints. Functionality and cardinality distinctions from S04 retained; no broader unique-name assumption. 
**LS9:** explicit admissible vocabulary, model class, equality criteria and consistent theory; keys have specific conditions; no inferred identity from string similarity, finite property match or absent difference. Domain-level source verification separate.
**Extraction:** MF-A-0059, related MF-A-0051 and MF-A-0023.

## 5. Bounded identity and context contract
Six separate identity lanes, one conceptual contract not six stores: carrier key (unique within snapshot), domain entity (denotation with criterion and evidence), occurrence (position/event/record ID), proposition/claim (interpreted content plus language/binding), evidence/receipt (origin, proof and scope), version (immutable snapshot/schema/operation profile). Expression/type and binding are subkeys of claim/occurrence lane, not automatically proposition equivalence. Equal values, same printed strings, alpha-renaming, structural isomorphism, logical equivalence, source co-reference and approved substitution are different relations. Retain both historical and current mappings; uncertain alias is candidate not merge. A mapping receipt binds source/target identities and lanes, profile/context/version, operation, checked witness and separate authority. Toy F06/F07 stipulate flags; no external checker. Context includes theory/assumptions, source snapshot, configuration/time, variable scope and units; use exact profile or explicitly certified transport. E.g. 1 metre=100 centimetres as typed magnitude (not identity of rods); 2u=2 under u=1 in declared units vs u=0 or differently interpreted unit changes result. No arbitrary substitution in belief/quotation. 
**MF-A-0004 total congruence**: q:D→D/E, total F:D^k→D. Commuting quotient operation exists iff E-equivalent tuples give E-equivalent outputs. Reuse earlier candidate, no promotion. **Partial extension MF-A-0055** additionally requires saturated domain. **Relation MF-A-0056** exact membership reflection iff coordinatewise saturation; existential image always preserves forward membership but may create new true answers. **Forth MF-A-0057** every quotient edge out of a class must have a concrete edge out of each representative into target class. Length-one necessity, induction sufficiency for lifting every finite class-walk from any start representative; exact endpoint, labels, simple walks and witness multiplicity not guaranteed. Full saturation stronger than Forth; goodE={a→b,b→d,c→d} with b~c demonstrates strict difference, badE={a→b,c→d} reuses MF-A-0022. 
**Equivalence of observations MF-A-0060** intersection of totalized observation kernels, valid only selected operations; expanding operation family refines classes. No claim identity resolution from observed equivalence. **B2 handoff MF-A-0061** two origin-distinct receipts for p vs one receipt give same current fact set yet different answer after withdrawal of shared origin r. Logical equivalence of current closure does not preserve revision or lineage. This is origin-specific withdrawal, not refutation of AGM extensionality. B2 must retain support occurrences/origin and check revision against clean recomputation; B3 remains separate. **Serialization/import MF-A-0062** exact or declared versioned correspondence, preserve IDs/origins/role bindings and refusal, no silent migration. JSON fixture deliberately only flat string fields. No claim Python import compatibility, historical format or actual backend.
Read-only repo checkpoint: stage1 bcd8c3a6aae4ca2124458e681063a1265962b212, canonical graph model blob b174b838bec42b8a34f721afc0b52ee8824dd975 (declarations and add_node/add_edge excerpt) specifies snapshot-unique node keys, explicit domain-level merge, permits duplicate/parallel relationships. Dedicated edge-ID absent in displayed type; need occurrence correspondence, not new defect. AE-46 backlog blob 7e9a4f564a163608eeee5f410e2882fcc85c2b5d OI-09/13/14, F2e.1/2/3 and F2f.1 records retain legacy IDs, codec/refusal, snapshot ownership, duplicate content collapse and orientation witness limits. These are existing recorded findings, not fresh CI or conformance. F2k replay/occurrence obligation inherited from packet, not full source/consumer census. No edits to official OIs, actual serializer, legacy imports, graph carrier or identity contract. S00 later verifies actual compatibility/consumers; residual required before engineering admission.

## 6. Executed finite reference checks
Exactly 18 outer fixtures. All passed. Toy JS uses small fixed sets, explicit binding tree comparison, finite 27 denotation maps for three names (nested in equality cases), two graph-lifting examples, explicit unary partial maps, flat JSON string records and stipulated alias receipt flags. F04/F05 are simple exact unit/binding arithmetic examples, not unit library or dimensional-analysis engine. F09/F10 finite assignment enumeration different from analytic quotient proof; no broad independent third-party oracle. F14–F16 explicitly compare quotient membership and original-edge walks; no actual backend. F03/F18 test toy serializer/refusal only, not current installed or historical imports. Table2 bibliographic arithmetic above is separate source check, not extra experiment. No production tests, dependencies or code. 
| ID | Discriminator | Result |
|---|---|---|
| F01 | Alpha-renaming preserves bound-variable structure | PASS |
| F02 | Identical printed free symbol differs across scopes; capture not alpha-equivalent | PASS |
| F03 | Identical payload distinct occurrence IDs; round trip preserves both | PASS |
| F04 | Typed magnitude equality does not imply entity identity | PASS |
| F05 | Same printed equation changes evaluation under units and assumptions | PASS |
| F06 | Stale alias and different context refused | PASS |
| F07 | Uncertain match and wrong operation/lane cannot authorize substitution | PASS |
| F08 | Tolerance relation nontransitive | PASS |
| F09 | Strict equality preserves extensional predicates | PASS |
| F10 | Equality closure, disequality, unknown and inconsistency distinct | PASS |
| F11 | Total quotient operation: compatible versus incompatible | PASS |
| F12 | Partial domain must be saturated | PASS |
| F13 | Partial output compatibility is independently necessary | PASS |
| F14 | Relation exact reflection requires saturation; forth weaker | PASS |
| F15 | Adverse quotient creates nonliftable path | PASS |
| F16 | Local forth condition lifts class-walk from every representative | PASS |
| F17 | Equivalent current bases can differ after the same origin withdrawal | PASS |
| F18 | Strict serialization refusal: duplicate IDs, missing origin, wrong version for alias | PASS |

```javascript
// Standalone S07 research reference, not production identity/serialization code.
const ok=(b,m)=>{if(!b)throw Error(m)};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const uniq=a=>[...new Set(a)].sort();
const clone=x=>JSON.parse(JSON.stringify(x));
const X=["a","b","c","d"],q=x=>({a:"A",b:"B",c:"B",d:"D"})[x];
const pairs=X.flatMap(x=>X.map(y=>[x,y]));
const equiv=(x,y)=>q(x)===q(y);
// Finite unary operation checker; undefined is null; allowed outputs in X.
const congruent=f=>pairs.every(([x,y])=>!equiv(x,y)||(f(x)===null&&f(y)===null)||(f(x)!==null&&f(y)!==null&&equiv(f(x),f(y))));
const quotient=f=>{if(!congruent(f))return null;return Object.fromEntries(X.map(x=>[q(x),f(x)===null?null:q(f(x))]))};
const rel=(E,x,y)=>E.some(([a,b])=>a===x&&b===y);
const quotientEdges=E=>uniq(E.map(([x,y])=>JSON.stringify([q(x),q(y)]))).map(s=>JSON.parse(s));
const saturated=E=>pairs.every(([x,y])=>pairs.every(([u,v])=>!equiv(x,u)||!equiv(y,v)||rel(E,x,y)===rel(E,u,v)));
const forth=E=>X.every(x=>quotientEdges(E).filter(([a])=>a===q(x)).every(([,B])=>E.some(([a,y])=>a===x&&q(y)===B)));
const walks=(E,x,labels)=>labels.reduce((ends,B)=>uniq(ends.flatMap(a=>E.filter(([u,v])=>u===a&&q(v)===B).map(e=>e[1]))),[x]);
const badE=[["a","b"],["c","d"]],goodE=[["a","b"],["b","d"],["c","d"]],fullE=[["a","b"],["a","c"],["b","d"],["c","d"]];
// Small binding-tree example. binder names are not keys; free variable scope is.
const alpha=(t,env=[])=>t.tag==="forall"?["forall",alpha(t.body,[t.name,...env])]:t.tag==="var"?(env.includes(t.name)?["bound",env.indexOf(t.name)]:["free",t.scope,t.name]):[t.tag,...t.args.map(a=>alpha(a,env))];
const variable=(name,scope)=>({tag:"var",name,scope});
const quantified=(n,f)=>({tag:"forall",name:n,body:{tag:"R",args:[variable(n,"local"),f]}});
const alias=(r,k)=>r.approved===true&&r.checked===true&&r.lane===k.lane&&r.context===k.context&&r.version===k.version&&r.operation===k.operation;
const k={lane:"domain",context:"c",version:"v1",operation:"readP"};
const receipt={...k,approved:true,checked:true};
// JSON-only identity sketch: strict fixed record keys, no unknown fields or nonstrings.
const keys=["id","claim","origin","version","from","to","relation"];
const valid=rows=>Array.isArray(rows)&&new Set(rows.map(r=>r.id)).size===rows.length&&rows.every(r=>Object.keys(r).length===keys.length&&keys.every(k=>typeof r[k]==="string"&&r[k].length>0));
const encode=rows=>{if(!valid(rows))throw Error("unsupported");return JSON.stringify(rows.map(r=>Object.fromEntries(keys.map(k=>[k,r[k]]))))};
const decode=s=>{const r=JSON.parse(s);if(!valid(r))throw Error("unsupported");return r};
const refuses=f=>{try{f();return false}catch{return true}};
const row={id:"e1",claim:"p",origin:"s1",version:"v1",from:"a",to:"b",relation:"R"};
const rows=[row,{...row,id:"e2"}];
// Pure equality fragment: enumerate all denotation maps for 3 names over 3 objects.
const names=["a","b","c"],vals=[0,1,2],assignments=vals.flatMap(a=>vals.flatMap(b=>vals.map(c=>({a,b,c}))));
const eqModels=(yes,no)=>assignments.filter(m=>yes.every(([a,b])=>m[a]===m[b])&&no.every(([a,b])=>m[a]!==m[b]));
const truth=(M,a,b)=>M.length===0?"INCONSISTENT":M.every(m=>m[a]===m[b])?"EQUAL":M.every(m=>m[a]!==m[b])?"DISTINCT":"UNKNOWN";
const cases=[
["F01","Alpha-renaming preserves bound-variable structure",()=>eq(alpha(quantified("x",variable("y","outer"))),alpha(quantified("z",variable("y","outer"))))],
["F02","Identical printed free symbol differs across scopes; capture not alpha-equivalent",()=>!eq(alpha(variable("x","c1")),alpha(variable("x","c2")))&&!eq(alpha(quantified("x",variable("y","outer"))),alpha(quantified("y",variable("y","outer"))))],
["F03","Identical payload distinct occurrence IDs; round trip preserves both",()=>valid(rows)&&eq(decode(encode(rows)),rows)&&rows[0].id!==rows[1].id&&eq(keys.filter(k=>k!=="id").map(k=>rows[0][k]),keys.filter(k=>k!=="id").map(k=>rows[1][k]))],
["F04","Typed magnitude equality does not imply entity identity",()=>100===1*100&&"rodA"!=="rodB"&&"length"!=="time"],
["F05","Same printed equation changes evaluation under units and assumptions",()=>2*1===2&&2*(1/100)!==2&&2*0!==2],
["F06","Stale alias and different context refused",()=>alias(receipt,k)&&!alias(receipt,{...k,version:"v2"})&&!alias(receipt,{...k,context:"d"})],
["F07","Uncertain match and wrong operation/lane cannot authorize substitution",()=>!alias({...receipt,approved:false},k)&&!alias({...receipt,checked:false},k)&&!alias(receipt,{...k,operation:"writeP"})&&!alias(receipt,{...k,lane:"occurrence"})],
["F08","Tolerance relation nontransitive",()=>Math.abs(0-1)<=1&&Math.abs(1-2)<=1&&Math.abs(0-2)>1],
["F09","Strict equality preserves extensional predicates",()=>{const M=eqModels([["a","b"]],[]);return M.length>0&&M.every(m=>(m.a===0)===(m.b===0))}],
["F10","Equality closure, disequality, unknown and inconsistency distinct",()=>truth(eqModels([["a","b"],["b","c"]],[]),"a","c")==="EQUAL"&&truth(eqModels([["a","b"]],[["b","c"]]),"a","c")==="DISTINCT"&&truth(eqModels([],[]),"a","b")==="UNKNOWN"&&truth(eqModels([["a","b"],["b","c"]],[["a","c"]]),"a","c")==="INCONSISTENT"],
["F11","Total quotient operation: compatible versus incompatible",()=>{const f=x=>({a:"b",b:"b",c:"c",d:"d"})[x],g=x=>({a:"a",b:"a",c:"d",d:"d"})[x],F=quotient(f);return !!F&&X.every(x=>F[q(x)]===q(f(x)))&&quotient(g)===null}],
["F12","Partial domain must be saturated",()=>{const f=x=>x==="b"?"a":null,g=x=>["b","c"].includes(x)?"a":null;return quotient(f)===null&&!!quotient(g)&&quotient(g).B==="A"}],
["F13","Partial output compatibility is independently necessary",()=>{const f=x=>x==="b"?"a":x==="c"?"d":null;return X.every(x=>!["b","c"].includes(x)||(f(x)!==null))&&quotient(f)===null}],
["F14","Relation exact reflection requires saturation; forth weaker",()=>saturated(fullE)&&forth(fullE)&&!saturated(goodE)&&forth(goodE)&&pairs.every(([x,y])=>rel(fullE,x,y)===rel(quotientEdges(fullE),q(x),q(y)))],
["F15","Adverse quotient creates nonliftable path",()=>rel(quotientEdges(badE),"A","B")&&rel(quotientEdges(badE),"B","D")&&walks(badE,"a",["B","D"]).length===0&&!forth(badE)],
["F16","Local forth condition lifts class-walk from every representative",()=>forth(goodE)&&eq(walks(goodE,"a",["B","D"]),["d"])&&["b","c"].every(x=>eq(walks(goodE,x,["D"]),["d"]))],
["F17","Equivalent current bases can differ after the same origin withdrawal",()=>{const B1=[{origin:"r",claim:"p"},{origin:"s",claim:"p"}],B2=[{origin:"r",claim:"p"}];const view=B=>uniq(B.map(x=>x.claim)),drop=B=>B.filter(x=>x.origin!=="r");return eq(view(B1),view(B2))&&eq(view(drop(B1)),["p"])&&eq(view(drop(B2)),[])}],
["F18","Strict serialization refusal: duplicate IDs, missing origin, wrong version for alias",()=>{const a=clone(row);delete a.origin;return refuses(()=>decode(JSON.stringify([row,row])))&&refuses(()=>decode(JSON.stringify([a])))&&refuses(()=>encode([{...row,unknown:"x"}]))&&!alias(receipt,{...k,version:"v0"})}]
];
const results=cases.map(([id,name,test])=>({id,name,pass:test()}));ok(results.every(x=>x.pass),"fixture failure");

console.log(results);
```

## 7. MF delta, deferrals and stop
[Active formal candidates](primary-examination/MF-formal-candidates.md) revision 8, adds MF-A-0055..0062 (62 total all PENDING). 452 historical groups and 54 prior atomic entries preserved. MF-A-0004 total congruence developed through partial extension, MF-A-0022 adverse path reused, no duplicate record for prior round trip or renaming. Typed dependencies proposed, not accepted; all source correspondence obligations unqualified. CRB-002 and MRB-010 retain unrestricted ontology alignment, entity resolution, full operation-family congruence/canonicalization and historical migration beyond selected consumers; MRB-006 advanced maintenance deferred beyond B2 selected scope. Necessary B2 support and identity conditions not waived. No new package, official OI or implementation.
**ACCEPTED_WITHIN_SCOPE**: three R5 sources at declared depth, all five modes, six lanes, explicit scoped substitutability criteria, 18 checks, eight candidates, repository read-only correspondence and documented residuals. Halpin screenshot failure leaves extracted notation/diagram discrepancies unresolved; no raw ratings or full published collation; no independent proof qualification, actual serializer/import compatibility or engine testing. Next S08-B maintenance/B2 upon owner continuation, then revision/B3. No new work started.
