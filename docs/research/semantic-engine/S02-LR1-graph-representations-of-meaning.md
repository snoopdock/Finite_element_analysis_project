# S02-LR1 — Graph representations of meaning: scoped fidelity and query contracts

**Date:** 2026-12-09. **Disposition:** ACCEPTED_WITHIN_SCOPE (research-only, bounded structural pilot and candidate extraction). Mathematics remains PENDING independent qualification. Owner authorized S02 after S01; R5 caps 3 core sources, 2 candidate encodings, 16 fixtures, no backend switch. Baseline main a252a136877f87a540e15a3e5a7b04ea2fc45baa. No production implementation, adapter modification, dependency, official OI disposition, S00 acceptance or next unit activation. Research script is a self-contained illustrative reference, not repository engine code. No assertion of current code behavior.

## 1. Selection and evidence manifest
Targeted ScholarGPT OpenAlex queries (2026-12-09): "John Corcoran Meanings of Form 2008" (first 5 of reported 9748, none exact); "Hogan Knowledge Graphs 2021" (first 5 of 16255, exact article and related book); "Angles Foundations of Modern Query Languages for Graph Databases" (first 5 of 6188, exact article). Service result counts are not screened studies. Keep R5 three core articles, exclude other hits, no replacement, broad survey or citation-ranking inference. U04 resolved by prior verified OpenAlex ID; full record W2098267354 returns 2008, Manuscrito 31(1),223–266, DOI null, publisher PDF link. Hogan W3010336026 DOI 10.1145/3447772; Angles W2668736619 DOI 10.1145/3104031. Same-title Hogan book excluded. Two surveys share authors/topic, not independent empirical confirmation.

| Source ID | Bibliography and version | Evidence examined |
|---|---|---|
| S02-R01 | John Corcoran (2008), Meanings of Form, Manuscrito 31(1),223–266. [PE-13](primary-examination/PE-13-U04-meanings-of-form.md); [publisher issue](https://www.cle.unicamp.br/cle/pt-br/product/243). | Exact mounted CORMOF.1.pdf, 164089 bytes, 44 pages, SHA256 3de64f0d408aa94d8ea261dd464ee8fff731b9f6a01b4953751fc07ec2e201a6 matches PE-13 and U04 prefix. pdftotext -layout; selected front matter, ACS pp237–239, Buffalo Usage pp246–249,251, other usages p260; individually rendered pp242,248. Prior full PE-13 reused, not full new reading; external copy not collated. |
| S02-R02 | Hogan et al. (2021), Knowledge Graphs, ACM Computing Surveys, [DOI](https://doi.org/10.1145/3447772); [arXiv 2003.02320v6, 11 Sep 2021](https://arxiv.org/pdf/2003.02320v6). | Web PDF, 135 pages, targeted excerpts §2.1, §2.2.1–3, §3.2.2–4, §3.3.1–4 (especially pp21–22, Figs18–19); p21 screenshot visually inspected. Not all 135 pages or appendix proofs read; no local digest/published collation. |
| S02-R03 | Renzo Angles, Marcelo Arenas, Pablo Barceló, Aidan Hogan, Juan Reutter, Domagoj Vrgoč (2017), Foundations of Modern Query Languages for Graph Databases, [DOI](https://doi.org/10.1145/3104031); [arXiv 1610.06264v3, 15 Jun 2017](https://arxiv.org/pdf/1610.06264v3). | Web PDF 59 pages; targeted excerpts §2 (Def2.3/Figs3–5), §3.1 (Def3.5, Ex3.6, match restrictions, simulation introduction), §4 path output/restrictions, pp37–38 summary tables and limitations; both attempted screenshots (physical indices10,11) failed despite readable extracted text. No visual verification of suspected table/notation anomalies or full publication collation. |

## 2. S02-R01 — Corcoran: LS2/4/5/8/9
**LS5:** terminology → alternative constituent format (ACS) → conceptualization → Buffalo logical-form usage → comparison with other uses (including Chateaubriand, mathematical structures) → conclusion. Targeted relevant sections, PE-13 supplies broader examination.
**LS4:** distinction between exact logical form in a declared language, schematic form (an expression may instantiate several), grammatical form and mathematical structure. Uniform category-preserving one-to-one substitution of content words keeps logical tokens and shared occurrences. Whole premise/conclusion arrangement is essential; separately normalized propositions can lose cross-proposition co-reference. ACS can generate strings that fail grammar (pp238–239), so product of local alternatives not universal valid instantiation. Conceptualization may choose different roles without a universal single logical analysis. Model isomorphism preserves distinguished structure, not merely adjacency.
**LS2:** (1) Does individual shape determine argument validity? No, pp248–249 compare valid and invalid arguments with same component forms; preserve joint variable/symbol roles. (2) Does matching a schema imply validity? No; same schematic pattern can have valid and invalid instances; formal validity requires declared logical profile. (3) Does unlabeled graph isomorphism establish meaning? No; interpretation, sorts, roles and named distinguished structure must correspond.
**LS8:** printed p248 visually confirms two categorical examples and one-premise comparison. Our restricted witness p⊨p vs p⊭q (v(p)=true,v(q)=false) captures shared-symbol issue, not Corcoran's exact example. Formal renaming theorem proposed only under all-valuations semantics with transported vocabulary. p251 distinguishes broad logical necessity sense of tautology from truth-functional tautology. No claim same logical form gives identical actual-world truth. PE-13 records related broader proofs; not requalified. Philosophical priority/Chateaubriand interpretations not independently investigated.
**LS9:** fixed logical vocabulary and model class, category-preserving bijections, coherent shared mapping across entire argument, explicit premise/conclusion roles; formal consequence not material or explanatory validity. Ordered syntactic roles and semantic premise-set semantics may differ. Grammar and instantiation conditions declared.
**Extraction:** MF-A-0018; MF-A-0015 and0019 use role preservation and grouped premises. Preserve MF-13-09/10/11 and MF-A-0008.

## 3. S02-R02 — Hogan et al.: LS2/4/5/8/9
**LS5:** graph model and query foundations (§2) → schema, identity, context (§3) → later deductive/inductive techniques and KG lifecycle; select only representation/identity/context and query excerpts for S02.
**LS4:** distinguish triple set representation, edge-labelled and property graphs, identity links, literal datatypes, reification and higher-arity context. A relation occurrence with qualifiers may require a separate occurrence identity. Reification describes a statement/edge without automatically asserting it. Context may qualify a node, edge or subgraph. Named graphs, edge IDs and annotations differ in grouping/interpretation; no universal semantic equivalence follows. Typed identifiers distinguish syntax from values and external referents.
**LS2:** (1) Can a triple set preserve duplicate reports? Not without occurrence IDs or equivalent retained information. Direct attributed multigraph can preserve distinct binary edge instances. (2) Does reification make a statement true? No, §3.3.2 explicitly warns against this; retain act, polarity, context and separate verification. (3) Are independent lists of qualifiers sufficient? No; §3.3.3 illustrates pairing problem (two periods in office), our F03 gives context/origin collision. Do not assign new pairing facts through cross-product.
**LS8:** p21 screenshot confirms reification nonassertion distinction, text pp21–22 discusses named graph/property graph/RDF* examples. The RDF* example describes representation without edge IDs in 2021; not current standards conformance assertion. Choice/flexibility depend on query/metadata model; not universal efficiency comparison. §3.2.2–3 shows naming/identity and lexical/datatype distinction; URI strings alone not proof of co-reference, literal interpretation depends on datatype. Formal incidence/edge inverse is our construction, not author theorem.
**LS9:** stable record IDs, typed term roles, preservation of scope, grouped metadata and datatype; source authority/identity external to carrier. Separate stored negative claim from object-level negation in selected logic; absence unknown. A named graph is not inherently a proof environment; scope semantics must be declared. No adoption of RDF, OWL or particular backend.
**Extraction:** MF-A-0015/16/17 and0021; related MF-A-0014 grounding unresolved.

## 4. S02-R03 — Angles et al.: LS2/4/5/8/9
**LS5:** two graph models (§2) → patterns and matching semantics (§3) → path queries (§4) → summary of query-language features, outputs/complexity and research gaps. Selected excerpts, no entire complexity proof survey.
**LS4:** Def2.3 finite vertex/edge sets disjoint, incidence function, label map and partial property-value map, single-valued model and variants. Def3.5 graph pattern match fixes constants and preserves edge incidence; homomorphisms may identify distinct variables. Distinctness restrictions can apply to nodes, edges or all variables; graph simulation is a different weaker match notion. Path semantics (all finite walks, shortest, simple, edge-nonrepeating) and output (Boolean, endpoint pairs, full paths) are separate axes; set versus bag counts separate. A match is a mapping within declared graph, not an external proof or independently grounded observation.
**LS2:** (1) Are two query matches necessarily two distinct entities or independent supports? No; explicit injectivity and identity policies needed. (2) Are finite graph queries always finite enumerations? Endpoint output finite; arbitrary matching walks can be infinitely many due to cycle, not every cyclic graph/query yields infinity. (3) Is a path in a quotient a path in original? No generally, F15 witness; even exact edge preservation alone does not ensure path lifting.
**LS8:** Reconstructed Ex3.6 from Fig4 edge table: edges e1 n1 acts_in, e2 n1 directs, e3 n3 acts_in into n2; two ordered edge selections yield 9 unrestricted, 4 node-distinct, 6 edge-distinct, 2 all-variable-distinct matches for this query (labels and names also distinct in latter). F14 executes enumeration of pairs, not actual language engine. Extracted Def2.3 item4 uses ρ in explanatory prose for labels despite λ in declaration; extracted final Ex3.6 row shows n1 alongside Anna Levine where incidence of e3 requires n3. Suspected notation/row typos or extraction anomalies; two screenshot calls failed, so not definitive print-error adjudication. Reconstruct from declared functions, retain source anomaly. Def3.5 edge conditions suffice for incident vertices; our general contract additionally requires explicit membership of any isolated pattern vertices. §4 examples establish potentially infinite walk sets, not undecidability of endpoint reachability; avoid literal general noncomputability conclusion. Language comparisons historical 2017, no current Cypher/SPARQL/Gremlin conformance inferred.
**LS9:** fixed finite graph/pattern, typed variables and constants, explicit identity/injectivity, matching/projection semantics, complete versus partial results, path policy and resource bounds. Distinguish bag multiplicity and original evidence; no assumption repeated matches independent.
**Extraction:** MF-A-0020/21/22; related to preservation and identity candidates. Broad query-language complexity and universal translations deferred.

## 5. Bounded encoding comparison and selection
Declare a finite syntactic record fragment F, not a new ontology or production schema. Term table T contains unique local term IDs and kind (entity, proposition, literal, witness), lexical string, datatype and scope. IDs are representation identifiers, not a unique-name assumption in object logic. Literal lexical form and datatype retained; witnesses retain local scope, no global identity or existential proof by ID. Record table R has unique occurrence ID, kind (relation or candidate positive ground rule), label, context, sign, act (assert/mention/candidate), origin, ordered list of term IDs (nonempty). For relation records position is argument role; for rules all but final slot are premises, final slot head, even empty premise. Rule records constrained positive and proposition targets. Origin is an opaque reference, not checked evidence. Collection order irrelevant, role order retained; no nested record references, unrestricted binding, arbitrary datatypes or semantics of object negation. All scalar metadata strings in reference. No representation of missing value as false.

| Source field | A: role-labelled incidence | B: direct attributed edge |
|---|---|---|
| Term table including isolated terms | tagged term vertices, exact payload | same |
| Occurrence ID / kind / label | tagged record vertex, metadata | unique edge ID and metadata, rel only |
| Ordered roles | one numbered edge per argument or premise/head slot | ordered source/target, two slots only |
| Context/sign/act/origin | exact record payload | exact edge payload |
| Arity | explicit slot count | exactly 2 |
| Grouped premise membership | one record vertex per rule; all slots retained | unsupported (refuse), not flattened |
| Validation | reconstruct and require exact image | reconstruct and require exact image on binary domain |

A: E creates disjoint tagged term and record vertices, edges with record ID/slot identity to typed target; D reconstructs table using role count, unique IDs, references and exact re-encoding check. Candidate theorem D(E(X))=X up to table order, not generic graph isomorphism or proof semantics. B: one directed attributed edge per binary relation occurrence, retaining IDs and metadata; BI inverse on supported domain only. Both sketches realizable in a sufficiently expressive directed attributed multigraph in principle; actual repository adapters untested. B reversible on binary fragment and potentially useful view, not inherently inferior. Arbitrary richer edge payload could encode tuples, outside defined B. **Selected research pilot: A for broader declared fragment**, B restricted view. Not production design adoption. No backend choice, extra graph engine or storage technology.

AND vs OR: rule inventory R1={{p,q}→h} and R2={{p}→h,{q}→h} yield identical flattened premise-to-head pairs {(p,h),(q,h)}. With seed {p}, R1 closure={p}; R2={p,h}. Flat view cannot support both correct closures from its own data. Instance of MF-A-0009; MF-A-0019 develops part of MF-A-0008 under fixed admitted positive rules. No assertion candidate rule is sound, nor logical equivalence of arbitrary encoded claims. Actual premise admissibility, evidence and proof checking remain S03/S08. Scope of rules fixed, no merging contexts or polarities.

Operation contract to qualify later: (1) decode round-trip for chosen profile; (2) preserve/reflection of declared queries, via Q_graph(E(X)) mapped back to Q_source(X) for explicitly specified Q; (3) preserve occurrence, source/qualifier association and identity under updates; (4) independently verify authorized rule/profile and evidence; (5) lossy view declares which operations cannot be recovered, refusal or bounded approximate result. No proof for arbitrary queries. Relational/group mapping cannot alone establish evidence-grounding MF-A-0014. S03/S07/S08/S05/S11 carry residuals.

## 6. Sixteen finite illustrative fixtures
Executed JavaScript in research tool, exact equality, no randomness. First attempt stopped on unavailable structuredClone in F13; replaced with JSON copy for this string/number JSON profile and reran all 16. Two encoding candidates only, fixed small data with ten term records. All tests passed, including expected refusals. Each fixture one discriminator; nested seed/evaluation cases not counted as new fixtures. Expected comparisons authored in same task, shared closure evaluator, not independent third-party oracle or formal qualification. F14 counts source example under its local conventions, not general node/edge injectivity relation. F15 checks one quotient witness and four repeated-loop lengths. F16 only four atomic argument forms. No engine library, graph backend, CI or production code exercised. Replay code preserved.

| Fixture | Discriminator | Result |
|---|---|---|
| F01 | Binary record and isolated nodes | PASS |
| F02 | Identical parallel occurrences; set-projection loss | PASS |
| F03 | Context/qualifier pairing collision | PASS |
| F04 | Ternary relation; binary direct view refuses | PASS |
| F05 | Repeated argument and ordered role | PASS |
| F06 | AND versus OR reason inventories; identical flattened pairs | PASS |
| F07 | Alternative reasons and all four seed subsets | PASS |
| F08 | Empty-premise rule represented by head slot | PASS |
| F09 | Explicit polarity and context, distinct from absence | PASS |
| F10 | Lexical string vs typed literal | PASS |
| F11 | Anonymous witness scope: local name collision | PASS |
| F12 | Mention versus assertion with separate origin/occurrence | PASS |
| F13 | Malformed incidence: duplicate slot, missing edge, dangling target, extra edge | PASS |
| F14 | Angles Example 3.6 match-policy counts | PASS |
| F15 | Quotient spurious path and cyclic walk output distinction | PASS |
| F16 | Local form collision; shared argument renaming | PASS |

```javascript
// Standalone research reference, not production implementation.
// Finite syntactic profile; metadata strings; collection order immaterial, role order significant.
const ok=(b,msg="invalid")=>{if(!b)throw Error(msg)};
const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
const clone=x=>JSON.parse(JSON.stringify(x));
const sortId=a=>[...a].sort((a,b)=>a.id<b.id?-1:a.id>b.id?1:0);
const string=x=>typeof x==="string";
const keys=(o,k)=>o&&eq(Object.keys(o).sort(),[...k].sort());
const norm=d=>{
  ok(keys(d,["terms","records"])&&Array.isArray(d.terms)&&Array.isArray(d.records));
  const terms=sortId(d.terms),records=sortId(d.records);
  for(const t of terms){ok(keys(t,["id","kind","lex","datatype","scope"])&&Object.values(t).every(string)&&t.id&&["entity","prop","literal","witness"].includes(t.kind));
    ok(t.kind!=="literal"||t.datatype);ok(t.kind!=="witness"||t.scope);}
  const index=new Map(terms.map(t=>[t.id,t]));ok(index.size===terms.length);
  ok(new Set(records.map(r=>r.id)).size===records.length);
  for(const r of records){ok(keys(r,["id","kind","label","ctx","sign","act","origin","targets"]));
    ok(["id","kind","label","ctx","sign","act","origin"].every(k=>string(r[k])&&r[k].length>0));
    ok(["rel","rule"].includes(r.kind)&&["+","-"].includes(r.sign)&&["assert","mention","candidate"].includes(r.act));
    ok(Array.isArray(r.targets)&&r.targets.length>=1&&r.targets.every(t=>index.has(t)));
    if(r.kind==="rule")ok(r.label==="rule"&&r.sign==="+"&&r.act==="candidate"&&r.targets.every(t=>index.get(t).kind==="prop"));
  }return {terms,records};
};
const tkey=id=>"t:"+id,rkey=id=>"r:"+id;
const edgeKey=(id,i)=>JSON.stringify([id,i]);
const meta=r=>{const {targets,...m}=r;return {...m,arity:targets.length}};
const E=d=>{d=norm(d);return {nodes:sortId([...d.terms.map(t=>({id:tkey(t.id),tag:"term",data:t})),...d.records.map(r=>({id:rkey(r.id),tag:"record",data:meta(r)}))]),edges:sortId(d.records.flatMap(r=>r.targets.map((t,i)=>({id:edgeKey(r.id,i),from:rkey(r.id),to:tkey(t),slot:i}))))}};
const graphNorm=g=>({nodes:sortId(g.nodes),edges:sortId(g.edges)});
const D=g=>{
  ok(keys(g,["nodes","edges"])&&Array.isArray(g.nodes)&&Array.isArray(g.edges));
  ok(new Set(g.nodes.map(n=>n.id)).size===g.nodes.length&&new Set(g.edges.map(e=>e.id)).size===g.edges.length);
  const ts=g.nodes.filter(n=>n.tag==="term").map(n=>n.data),rs=g.nodes.filter(n=>n.tag==="record");
  const targets=new Map(ts.map(t=>[tkey(t.id),t.id]));
  const records=rs.map(n=>{const {arity,...r}=n.data;const a=g.edges.filter(e=>e.from===n.id).sort((a,b)=>a.slot-b.slot);
    ok(Number.isInteger(arity)&&arity>=1&&arity===a.length&&a.every((e,i)=>e.slot===i&&targets.has(e.to)));
    return {...r,targets:a.map(e=>targets.get(e.to))}});
  const d=norm({terms:ts,records});ok(eq(E(d),graphNorm(g)),"not exact image");return d;
};
// B: direct attributed edge view, binary rel records only; no silent flattening.
const B=d=>{d=norm(d);ok(d.records.every(r=>r.kind==="rel"&&r.targets.length===2),"unsupported direct view");
  return {nodes:sortId(d.terms.map(t=>({id:tkey(t.id),tag:"term",data:t}))),edges:sortId(d.records.map(r=>({id:rkey(r.id),from:tkey(r.targets[0]),to:tkey(r.targets[1]),data:meta(r)})))};
};
const BI=g=>{
  ok(keys(g,["nodes","edges"])&&Array.isArray(g.nodes)&&Array.isArray(g.edges));
  const terms=g.nodes.map(n=>n.data),idx=new Map(terms.map(t=>[tkey(t.id),t.id]));
  const records=g.edges.map(e=>{const {arity,...r}=e.data;ok(arity===2&&idx.has(e.from)&&idx.has(e.to));return {...r,targets:[idx.get(e.from),idx.get(e.to)]}});
  const d=norm({terms,records});ok(eq(B(d),graphNorm(g)));return d;
};
const term=(id,kind="entity",lex=id,datatype="",scope="")=>({id,kind,lex,datatype,scope});
const rec=(id,targets,patch={})=>({id,kind:"rel",label:"R",ctx:"c0",sign:"+",act:"assert",origin:"s0",targets,...patch});
const rule=(id,targets)=>rec(id,targets,{kind:"rule",label:"rule",act:"candidate"});
const terms=[term("a"),term("b"),term("c"),term("p","prop"),term("q","prop"),term("h","prop"),term("l1","literal","1","integer"),term("l2","literal","1","string"),term("w1","witness","b0","","g1"),term("w2","witness","b0","","g2")];
const data=(...records)=>({terms,records});
const Aok=d=>eq(D(E(d)),norm(d));
const Bok=d=>eq(BI(B(d)),norm(d));
const refuses=f=>{try{f();return false}catch{return true}};
const flat=d=>[...new Set(d.records.filter(r=>r.kind==="rule").flatMap(r=>r.targets.slice(0,-1).map(p=>JSON.stringify([p,r.targets.at(-1)]))))].sort();
const enabled=(r,S)=>r.targets.slice(0,-1).every(p=>S.has(p));
const heads=(d,S)=>d.records.filter(r=>r.kind==="rule"&&enabled(r,S)).map(r=>r.targets.at(-1));
const closure=(d,seed)=>{const S=new Set(seed);for(;;){const n=S.size;heads(d,S).forEach(h=>S.add(h));if(S.size===n)return [...S].sort()}};
const and=data(rule("j",["p","q","h"])),or=data(rule("j1",["p","h"]),rule("j2",["q","h"]));
const cases=[
["F01","Binary record and isolated nodes",()=>{const d=data(rec("r",["a","b"]));return Aok(d)&&Bok(d)&&D(E(d)).terms.length===terms.length}],
["F02","Identical parallel occurrences; set-projection loss",()=>{const d=data(rec("r1",["a","b"]),rec("r2",["a","b"]));return Aok(d)&&Bok(d)&&B(d).edges.length===2&&new Set(d.records.map(r=>JSON.stringify([r.label,...r.targets]))).size===1}],
["F03","Context/qualifier pairing collision",()=>{const d1=data(rec("r1",["a","b"],{ctx:"c1",origin:"s1"}),rec("r2",["a","b"],{ctx:"c2",origin:"s2"})),d2=data(rec("r1",["a","b"],{ctx:"c1",origin:"s2"}),rec("r2",["a","b"],{ctx:"c2",origin:"s1"}));const loss=d=>["ctx","origin"].map(k=>d.records.map(r=>r[k]).sort());return Aok(d1)&&Aok(d2)&&Bok(d1)&&Bok(d2)&&eq(loss(d1),loss(d2))&&!eq(E(d1),E(d2))}],
["F04","Ternary relation; binary direct view refuses",()=>{const d=data(rec("r",["a","b","c"]));return Aok(d)&&refuses(()=>B(d))}],
["F05","Repeated argument and ordered role",()=>{const d1=data(rec("r",["a","a","b"])),d2=data(rec("r",["a","b","a"]));return Aok(d1)&&Aok(d2)&&!eq(E(d1),E(d2))&&eq([...d1.records[0].targets].sort(),[...d2.records[0].targets].sort())}],
["F06","AND versus OR reason inventories; identical flattened pairs",()=>Aok(and)&&Aok(or)&&refuses(()=>B(and))&&eq(flat(and),flat(or))&&eq(closure(D(E(and)),["p"]),["p"])&&eq(closure(D(E(or)),["p"]),["h","p"])],
["F07","Alternative reasons and all four seed subsets",()=>Aok(or)&&[[],["p"],["q"],["p","q"]].every(S=>eq(closure(and,S),closure(D(E(and)),S))&&eq(closure(or,S),closure(D(E(or)),S)))&&heads(or,new Set(["p","q"])).length===2],
["F08","Empty-premise rule represented by head slot",()=>{const d=data(rule("empty",["h"]));return Aok(d)&&eq(closure(D(E(d)),[]),["h"])&&refuses(()=>B(d))}],
["F09","Explicit polarity and context, distinct from absence",()=>{const d=data(rec("pos",["a","b"]),rec("neg",["a","b"],{sign:"-",ctx:"c1"}));return Aok(d)&&Bok(d)&&D(E(d)).records.some(r=>r.sign==="-"&&r.ctx==="c1")&&!D(E(d)).records.some(r=>r.targets.includes("c"))}],
["F10","Lexical string vs typed literal",()=>{const d=data(rec("r1",["a","l1"]),rec("r2",["a","l2"]));return Aok(d)&&Bok(d)&&terms[6].lex===terms[7].lex&&terms[6].datatype!==terms[7].datatype}],
["F11","Anonymous witness scope: local name collision",()=>{const d=data(rec("r1",["a","w1"]),rec("r2",["a","w2"]));return Aok(d)&&Bok(d)&&terms[8].lex===terms[9].lex&&terms[8].scope!==terms[9].scope}],
["F12","Mention versus assertion with separate origin/occurrence",()=>{const d=data(rec("r1",["a","b"]),rec("r2",["a","b"],{act:"mention",origin:"s2"}));return Aok(d)&&Bok(d)&&D(E(d)).records.filter(r=>r.act==="assert").length===1}],
["F13","Malformed incidence: duplicate slot, missing edge, dangling target, extra edge",()=>{const g=E(data(rec("r",["a","b"])));const a=clone(g),b=clone(g),c=clone(g),d=clone(g);a.edges[1].slot=0;b.edges.pop();c.edges[0].to="t:absent";d.edges.push({id:"extra",from:"t:a",to:"t:b",slot:0});return [a,b,c,d].every(x=>refuses(()=>D(x)))}],
["F14","Angles Example 3.6 match-policy counts",()=>{const edges=[{id:"e1",person:"n1",label:"acts_in"},{id:"e2",person:"n1",label:"directs"},{id:"e3",person:"n3",label:"acts_in"}];const pairs=edges.flatMap(a=>edges.map(b=>[a,b]));const n=([a,b])=>a.person!==b.person,e=([a,b])=>a.id!==b.id,l=([a,b])=>a.label!==b.label;return eq([pairs.length,pairs.filter(n).length,pairs.filter(e).length,pairs.filter(x=>n(x)&&e(x)&&l(x)).length],[9,4,6,2])&&pairs.some(x=>e(x)&&!n(x))&&!pairs.some(x=>n(x)&&!e(x))}],
["F15","Quotient spurious path and cyclic walk output distinction",()=>{const path=(edges,a,b)=>edges.some(([x,y])=>x===a&&edges.some(([z,w])=>z===y&&w===b));const edges=[["a","b"],["c","d"]],q=x=>["b","c"].includes(x)?"bc":x;const loops=Array.from({length:4},(_,i)=>Array(i+1).fill("e"));return !path(edges,"a","d")&&path(edges.map(e=>e.map(q)),"a","d")&&new Set(loops.map(x=>JSON.stringify(x))).size===4&&loops.filter(x=>new Set(x).size===x.length).length===1}],
["F16","Local form collision; shared argument renaming",()=>{const assignments=[[false,false],[false,true],[true,false],[true,true]],valid=(x,y)=>assignments.every(v=>!v[x]||v[y]);return valid(0,0)&&valid(1,1)&&!valid(0,1)&&!valid(1,0)}]
];
const results=cases.map(([id,name,test])=>({id,name,pass:test()}));
ok(results.every(x=>x.pass),"fixture failure");

console.log(results);
```

## 7. MF delta, deferrals and closure
Eight new atomic records MF-A-0015..0022, PENDING, [active register](primary-examination/MF-formal-candidates.md) Revision 3, 22 total. Original 452 groups and 14 prior candidates retained. MF-A-0008/0009/0014 clarified without promoting. Mathematics has provenance, setting, statement/witness, sketch, dependencies, limits and correspondence obligations. No independent proof reviewer or production application. Extended cross-ontology mapping, unrestricted query equivalence/complexity, arbitrary provenance algebra and full graph canonicalization defer under existing CRB-002/MRB-010; advanced logical fragments MRB-005/006. Add scoped backlink notes to CRB/MRB only; no new package count, deletion or official OI. Necessary correspondence for chosen fragment not waived; full proof and implementation gated.
**ACCEPTED_WITHIN_SCOPE**: three sources reviewed at declared depth, all five modes applied, two explicit bounded sketches and pilot choice with mapping/refusal, 16 checks, MF delta and backlog traceability. Angles visual inspection failure documented, not definitive printed typo or blocker to scoped reconstructed checks. No independent mathematical qualification, actual adapter/caller census or semantic architecture selection. Next per approved R5 dependency order: S08 core/B1 before S03-I/I1 and S03 (not S03 automatically). Stop pending owner continuation; S00/implementation separate.
