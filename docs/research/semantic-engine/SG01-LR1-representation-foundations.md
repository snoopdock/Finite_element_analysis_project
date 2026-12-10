# SG01-LR1 — Foundations of semantic graph representation

**Date:** 2026-12-10. **Disposition:** ACCEPTED_WITHIN_SCOPE — restricted representation requirements and research reference only. Two approved source lineages, targeted examination, 12 named fixtures, no engineering admission or independent mathematical qualification. Main research baseline 1d9926517341363dca2e7bc171bc5288c96b5b34. Approach B, QF and S00 held. SGFS is a representation portfolio, not one required data structure.

## 1. Manifest and evidence

- SG-R01: W. A. Woods, *What's in a Link: Foundations for Semantic Networks*, BBN Report 3072 / AI Report 38, November 1975, AD-A022584. Owner-supplied 76-page report, SHA-256 b4ece1fe79b9f8d6051e53792886ea5cc3cd9311141c00f8a9e04b583ca121d1. Targeted introduction pp.1–3, §III.1–10 printed pp.15–35 (PDF 19–39), selected §IV.3–6 pp.51–68 (PDF 55–72). Imperfect scan extraction; visually inspected printed pp.16,35 (PDF 20,39). No full critical reading or publisher chapter collation. ScholarGPT 1975 keyword search first five no exact hit; fielded title/author search returned 1988 bibliographic record W4239609227, DOI 10.1016/b978-1-4832-1446-7.50014-5; not the supplied report, not substituted.
- SG-R02: John F. Sowa, *Conceptual Graphs*, Handbook of Knowledge Representation (2008), Ch.5, DOI 10.1016/S1574-6526(07)03005-2, ScholarGPT exact record W1553715658, pp.213–237 (intake included following p.238 boundary); PDF p.242 starts 213. Owner-supplied 1035-page handbook SHA-256 85c70ecd67109a7b6d4d33bbcad13f6b92af1c1b26d1250c648c2848d39f1fc8. Selected §§5.1–5.3 pp.213–226, §5.4 pp.230–233 and §5.5 opening p.233. Visually inspected Figs.5.1,5.4/5.5 at PDF pp.243,245. Source describes ISO CL dialects and research extensions; no fresh CL-standard audit.
- No new core sources. R5 S01/02/04/07 and MF records reused, not independently requalified. ScholarGPT metadata distinguished from PDF reading.

## 2. LS2 critical inquiry

1. Can logical adequacy, translation fidelity and operational usefulness be tested together? Woods III.1 separates all three; a lossless codec does not establish correct natural-language translation, useful inference or factual interpretation. Separate obligations.
2. Is every link an assertion? Woods III.7–10, pp.28–35, separates predication and structural links forming a proposition; storing content need not assert it. Sowa 5.4 Fig.5.16 distinguishes embedded belief/desire and actual existence. Preserve content and assertion/quotation separately, without implementing intensional semantics.
3. Is semantic equivalence enough to choose one universal representation? Woods III.2 questions universal effective canonicalization and notes directional implication still requires inference. Sowa 5.2 pp.218–222 states logical equivalence of full CL dialect translations without preservation of all syntax, and gives actor input/output loss. Logical equivalence does not establish occurrence, execution or representation compatibility.

## 3. LS4 concept inventory and primitive signature

| Concept | Source | Proposed distinction |
|---|---|---|
| Notation and interpretation | Woods III.1,3; Sowa 5.1–2 | Graph syntax, interpretation and source correspondence separate. |
| Concept, referent, occurrence | Sowa Fig.5.1 p214, CGIF p219, Fig.5.7 p220; Woods III.4–6 | IDs not denotations; no unique-name assumption. |
| Relation signature | Woods III.7–9 pp28–34; Sowa Fig.5.1 | Predicate, arity, argument order/roles, types and scope; occurrence not endpoint pair. |
| Structural vs assertional link | Woods III.10 p35 | Structural incidence builds content; separate assertion occurrence with holder/source/scope for admission; assertion not truth. |
| Context and binding | Woods IV.6; Sowa Fig.5.4 p216 | Scope is semantic, adjacency insufficient; no quantifier codec implemented. |
| Function vs relation | Sowa 5.2 pp220–222 | Ordered I/O roles do not establish functionality or definedness. |
| Type | Sowa 5.2 p218 | Logical type restriction differs from structural type rejection. Distinguish invalid, false in a model, unknown and unsupported. |
| Canonicalization | Woods III.2 pp16–20; Sowa p222 | Distinguish exact serialization, graph isomorphism, logical equivalence, operation-relative identity and directional entailment. |

Proposed abstract signature (our reconstruction, not source definition): finite disjoint sorts T (term occurrences), P (predicate symbols), R (relation occurrences), C (scopes), A (assertion records), arity k:P→positive integers, role sequence and argument types, arg(r,i)∈T, predicate(r)∈P, scope(r)∈C, denotation map only under named interpretation. Assertion record a identifies content r, holder, context/version and act; source evidence separate. Full signature is conceptual; implemented subset folds act into record, opaque scope IDs, no holder/version or real source evidence. Disjoint tags preserve term/record namespaces. Types are strict structural admissibility in reference, not CGIF semantics.

## 4. LS5 structure mapping and portfolio

Woods requirements → logical adequacy + translation + useful inference. Sowa explicit role-labelled incidence, typed descriptions, context/coreference and formal translation → distinct representation/operation profiles. Fig.5.1 event Go has agent John, destination Boston, instrument bus; existential variables and relational conjunction cannot be recovered from arbitrary untyped adjacency. Fig.5.4 gives same conditional in EG and CG but different link interpretations. Fig.5.7 uses coreference across contexts, not name-string matching. Source p221 multiple-output actor translated into four-argument relation loses input/output distinction unless supplementary functional constraints are specified. Sowa 5.3 pp224–226 distinguishes equivalence (copy/simplify), specialization (join/restrict), generalization (detach/unrestrict), with direction of model inclusion; a join may strengthen, not infer, input. Calculus qualification belongs SG02–05.

| Profile | Admitted operation | Status |
|---|---|---|
| A direct edge | Binary records with exact edge occurrence ID, ordered endpoints and full fields | Reference exact on selected fragment |
| B incidence | Term vertices, relation vertices and numbered role-labelled edges | Reference exact on selected finite fragment |
| C scoped graph | Explicit regions/bindings/negation, scope-aware interpretation | SG03/04; not executed |
| Term/actor specialized profile | Ordered inputs/outputs, partiality and functional interpretation | SG06; not established by labels |

For admitted X, D_p(E_p(X))=X: recover unique tagged IDs, ordered slots, labels and retained fields. This is a specialization of MF-A-0015/0016, not new general theorem. On common binary fragment T_AB=E_B∘D_A and T_BA=E_A∘D_B, exact on images. Reference preserves collection order; mathematical table equality may ignore order, not argument order. B→A outside binary fragment refuses; not theorem that property graphs cannot encode n-ary data. Profiles complementary by function, no performance competition. Actual graph storage and canonical Graph Engine edge ID/metadata support unverified.

## 5. LS8 fact check and mathematical reconstruction

- Woods III.2: let L be nonempty effectively enumerable language of finite strings with decidable syntactic equality, E equivalence on L. If total computable canonical c:L→L has c(x) E x and c(x)=c(y) iff x E y, then E decidable by computing and comparing c. Conversely if E decidable, enumerate L and select first E-equivalent representative; terminates because x occurs, unique earliest index per class. Our elementary computational reconstruction, not source theorem verbatim; new candidate MF-A-0111. Does not prove English equivalence undecidable, independently prove semigroup word-problem theorem, or imply efficient canonicalization. F12 finite Boolean truth vectors discriminate commutation from one-way entailment; no unrestricted logical normalization.
- Woods III.10: F05 identical predicate/arguments, different act, yields different recorded assertion query. MF-A-0009 fiber obstruction. Not counterexample to CG semantics, but to lossy operational view.
- Sowa 5.1–2: F02/03/04/08 higher arity, argument order, occurrence multiplicity and denotation ambiguity. F10 strict reference rejects missing role metadata even though ordered predicate tuple remains; externally fixed signature might recover roles, so no universal information-loss claim. No function totality/uniqueness proven.
- Sowa p218 type mismatch: F07 strict profile refuses wrong typed argument; not evaluation of source negated CGIF example. Structural schema intentionally differs from CGIF. MF-A-0050/0054 reuse.
- Woods IV.6: two-element equality relation R(x,y) iff x=y gives ∀x∃y R true and ∃y∀x R false (F11), finite discriminator independent of source integer example. Scope not implemented; SG04 needed.
- Sowa p222 semantic translation may change syntax; F12 conjunction commutation same truth vector, source expression order differs. No full CL verification. Preserve distinct source occurrence and operational observations where contract requires them.

## 6. LS9 assumptions, algorithm contract and limits

Plain JSON-shaped records, fixed four predicate signatures, 8 terms, 2 scopes, ≤4 records, max arity 4, ≤12 vertices, ≤16 incidence edges; no function evaluation, quantifier parser, graph homomorphism, real mutation, inference, natural language parsing or source grounding. Exact schema/version stipulated, not arbitrary hostile JSON. Act asserted/quoted only; no actual authority. Tags separate sorts; slot numbering starts at 0. No closed-world inference. E validates and builds A or B; D reconstructs and checks selected slot/role/cardinality/referential obligations; claim query selects recorded asserted occurrence IDs by exact scope. Error means refusal on declared adverse input, not logical false. Decoder not complete wire-format validator, unknown-field checks and fully independent validator absent. Finite loops over capped inventories; no search/rewrite/saturation, no external calls inside replay. F11 finite domain 2 and F12 four valuations. Expected answers specified by investigator, not independent review; source oracles and production behavior unverified. First attempt stopped before any fixture because structuredClone absent in runtime; replaced with JSON copy appropriate for restricted plain records; second execution below. No broader second corpus or extra fixtures.

## 7. Executed finite reference

12/12 named fixtures matched expected outcomes; structure, behavior and input/output discriminators. Code and returned result:

```javascript
function replaySG01(){
 const sig={calls:["Function","Function"],between:["Number","Number","Number"],divide:["Number","Number","Number","Number"],owns:["Person","Object"]};
 const roles={calls:["caller","callee"],between:["left","middle","right"],divide:["input1","input2","output1","output2"],owns:["owner","object"]};
 const clone=x=>JSON.parse(JSON.stringify(x)),eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
 const T=[["f","Function"],["g","Function"],["a","Number"],["b","Number"],["c","Number"],["d","Number"],["p","Person"],["q","Object"]].map(([id,type])=>({id,type}));
 const rec=(id,pred,args,scope="s1",act="asserted")=>({id,pred,args,scope,act});
 const input=records=>({terms:clone(T),scopes:["s1","s2"],records});
 const chk=(b,m)=>{if(!b)throw Error(m)};
 function validate(x){
  chk(x.terms.length<=8&&x.records.length<=4&&x.scopes.length<=2,"LIMIT");
  for(const a of [x.terms.map(t=>t.id),x.records.map(r=>r.id),x.scopes])chk(new Set(a).size===a.length,"ID");
  const types=new Map(x.terms.map(t=>[t.id,t.type]));
  for(const r of x.records){
   chk(Object.hasOwn(sig,r.pred),"PRED");chk(r.args.length===sig[r.pred].length,"ARITY");chk(x.scopes.includes(r.scope),"SCOPE");chk(["asserted","quoted"].includes(r.act),"ACT");
   r.args.forEach((v,i)=>chk(types.get(v)===sig[r.pred][i],"SLOT_TYPE"));
  }
 }
 function enc(x,p){
  validate(x);chk(["A","B"].includes(p),"PROFILE");if(p==="A")chk(x.records.every(r=>r.args.length===2),"UNSUPPORTED");
  const vertices=x.terms.map(t=>({tag:"term",...t})),edges=[];
  for(const {id,pred,args,scope,act} of x.records){
   if(p==="A")edges.push({id,pred,scope,act,from:args[0],to:args[1]});
   else{vertices.push({tag:"record",id,pred,scope,act});args.forEach((to,i)=>edges.push({from:id,to,slot:i,role:roles[pred][i]}))}
  }
  return {profile:p,scopes:[...x.scopes],vertices,edges};
 }
 function dec(g){
  chk(["A","B"].includes(g.profile),"PROFILE");chk(g.vertices.length<=12&&g.edges.length<=16,"LIMIT");chk(g.vertices.every(v=>v.tag==="term"||(g.profile==="B"&&v.tag==="record")),"TAG");
  const terms=g.vertices.filter(v=>v.tag==="term").map(({id,type})=>({id,type}));let records;
  if(g.profile==="A")records=g.edges.map(({id,pred,scope,act,from,to})=>rec(id,pred,[from,to],scope,act));
  else{const vs=g.vertices.filter(v=>v.tag==="record");chk(new Set(vs.map(v=>v.id)).size===vs.length,"ID");chk(g.edges.every(e=>vs.some(v=>v.id===e.from)),"ORPHAN");records=vs.map(v=>{chk(Object.hasOwn(sig,v.pred),"PRED");const es=g.edges.filter(e=>e.from===v.id).sort((a,b)=>a.slot-b.slot);chk(es.length===sig[v.pred].length&&es.every((e,i)=>e.slot===i&&e.role===roles[v.pred][i]),"SLOT");return rec(v.id,v.pred,es.map(e=>e.to),v.scope,v.act)})}
  const x={terms,scopes:[...g.scopes],records};validate(x);return x;
 }
 const refuse=(f,m)=>{try{f()}catch(e){return e.message===m}return false};
 const round=(x,p)=>eq(dec(enc(x,p)),x),claim=(x,s)=>x.records.filter(r=>r.scope===s&&r.act==="asserted").map(r=>r.id),flat=x=>x.records.map(r=>[r.pred,...r.args]);
 const out=[];const test=(id,description,ok)=>{chk(ok,id);out.push({id,description,pass:ok})};
 const x=input([rec("r","calls",["f","g"])]),y=input([rec("r","calls",["g","f"])]),tern=input([rec("r","between",["a","b","c"])]),dup=input([rec("r1","calls",["f","g"]),rec("r2","calls",["f","g"])]),quoted=input([rec("r","calls",["f","g"],"s1","quoted")]),scoped=input([rec("r","calls",["f","g"],"s2")]);
 test("F01","Binary exact in A and B",round(x,"A")&&round(x,"B")&&eq(dec(enc(x,"A")),dec(enc(x,"B"))));
 test("F02","Ternary exact in B; A refuses",round(tern,"B")&&refuse(()=>enc(tern,"A"),"UNSUPPORTED"));
 test("F03","Swapped roles differ; unordered arguments collide",round(y,"B")&&!eq(enc(x,"B"),enc(y,"B"))&&eq([...x.records[0].args].sort(),[...y.records[0].args].sort()));
 test("F04","Two occurrences, one predicate tuple",round(dup,"A")&&round(dup,"B")&&new Set(flat(dup).map(v=>JSON.stringify(v))).size===1&&dec(enc(dup,"B")).records.length===2);
 test("F05","Same content; different assertion/quotation query",eq(flat(x),flat(quoted))&&round(quoted,"B")&&eq(claim(dec(enc(x,"B")),"s1"),["r"])&&eq(claim(dec(enc(quoted,"B")),"s1"),[]));
 test("F06","Scoped assertion selection",round(scoped,"B")&&eq(claim(dec(enc(scoped,"B")),"s1"),[])&&eq(claim(dec(enc(scoped,"B")),"s2"),["r"]));
 const bad=input([rec("r","owns",["q","p"])]);
 test("F07","Structural type refusal, not model falsity",refuse(()=>enc(bad,"A"),"SLOT_TYPE")&&refuse(()=>enc(bad,"B"),"SLOT_TYPE"));
 const ids=x.records[0].args,m1={f:0,g:0},m2={f:0,g:1};
 test("F08","Two identifiers may denote one or two objects",round(x,"A")&&new Set(ids.map(i=>m1[i])).size===1&&new Set(ids.map(i=>m2[i])).size===2);
 const g=enc(x,"B");g.edges[1].slot=0;
 test("F09","Duplicate slot refused",refuse(()=>dec(g),"SLOT"));
 const actor=input([rec("r","divide",["a","b","c","d"])]),erased=clone(enc(actor,"B"));erased.edges.forEach(e=>delete e.role);
 test("F10","I/O labels retained; omission refused, not functionality proof",round(actor,"B")&&refuse(()=>dec(erased),"SLOT")&&refuse(()=>enc(actor,"A"),"UNSUPPORTED"));
 const D=[0,1],R=(x,y)=>x===y;
 test("F11","∀x∃y R true; ∃y∀x R false, outside codec",D.every(x=>D.some(y=>R(x,y)))&&!D.some(y=>D.every(x=>R(x,y))));
 const W=[[false,false],[false,true],[true,false],[true,true]],a=W.map(([p,q])=>p&&q),b=W.map(([p,q])=>q&&p),c=W.map(([p,q])=>p);
 test("F12","Truth vectors commute; directional entailment differs from equality",eq(a,b)&&!eq(a,c)&&a.every((v,i)=>!v||c[i])&&!c.every((v,i)=>!v||a[i]));
 return {fixtures:out.length,passed:out.filter(x=>x.pass).length,results:out};
}
console.log(JSON.stringify(replaySG01(),null,2));
```

```json
{
  "fixtures": 12,
  "passed": 12,
  "results": [
    {
      "id": "F01",
      "description": "Binary exact in A and B",
      "pass": true
    },
    {
      "id": "F02",
      "description": "Ternary exact in B; A refuses",
      "pass": true
    },
    {
      "id": "F03",
      "description": "Swapped roles differ; unordered arguments collide",
      "pass": true
    },
    {
      "id": "F04",
      "description": "Two occurrences, one predicate tuple",
      "pass": true
    },
    {
      "id": "F05",
      "description": "Same content; different assertion/quotation query",
      "pass": true
    },
    {
      "id": "F06",
      "description": "Scoped assertion selection",
      "pass": true
    },
    {
      "id": "F07",
      "description": "Structural type refusal, not model falsity",
      "pass": true
    },
    {
      "id": "F08",
      "description": "Two identifiers may denote one or two objects",
      "pass": true
    },
    {
      "id": "F09",
      "description": "Duplicate slot refused",
      "pass": true
    },
    {
      "id": "F10",
      "description": "I/O labels retained; omission refused, not functionality proof",
      "pass": true
    },
    {
      "id": "F11",
      "description": "∀x∃y R true; ∃y∀x R false, outside codec",
      "pass": true
    },
    {
      "id": "F12",
      "description": "Truth vectors commute; directional entailment differs from equality",
      "pass": true
    }
  ]
}
```

## 8. MF and backlog reconciliation

New MF-A-0111 only (computable canonical form ↔ decidable equivalence under enumerable syntax); pending independent review. Reuse/refine MF-A-0009 fiber criterion, 0013 compositional correspondence, 0014 evidence grounding, 0015/0016 encoding, 0017 loss of joint qualifiers, 0024 scope selection, 0048/0049 binding and witness, 0050/0051/0054 schema/denotation/truth, 0055/0060/0062 operation-relative and version identity, 0038 factual admission, 0102 typed target boundary. No duplicate record for finite codec or scope collision. 452 historical groups unchanged, prior 110 active records retained. SG01 output primitive signature and A/B codec profiles, not SGFS normative specification.

MRB-010 selected actual codec/carrier/source/version correspondence remains mandatory before implementation; global canonicalization deferred. MRB-001 unrestricted quantified/modal validity, full CL/IKL and full calculus deferred; SG03/04 bounded syntax/satisfaction required, not deferred wholesale. CRB-001 intensional belief/desire and natural-language meaning, CRB-002 broad ontology alignment/referent resolution, CRB-004 general expression/program/science equivalence deferred. No general assertional ontology or source parser accepted. Existing backlog dispositions unchanged; no new package, official OI or engineering changes. SG02 next: Chein/Mugnier specified sections, type hierarchy, markers, exact homomorphism and logical fragment. SG03/04 regions/binders; SG05 inference; SG06 actor/term evaluation; SG07 guarded transformations; SG08 portfolio and revised qualification. 1/8 units disposed; stop.
