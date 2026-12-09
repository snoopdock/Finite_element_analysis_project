# S11 / S03-I/I3-LR1 — Shared representation, domain-specific interpretation and conditional/factual correspondence

**Date:** 2026-12-09. **Disposition:** ACCEPTED_WITHIN_SCOPE for S11 and shared S03-I/I3 bounded research only. Main baseline f00d34ec410a10f849b9c5002155c2d94c20d3b6; S09 accepted at 5e7c979dfd436c362baeaffde8b1703398b8119b. Owner continued S11 and associated units with LS2/4/5/8/9. Exactly one software specimen and one scientific model with adverse perturbations; sixteen named fixtures, no additional I3 quota. No Supervisor code, S00, official OI disposition, production changes, backend selection or independent mathematical qualification.

## 1. Source and provenance manifest

Exactly three approved R5 core publications, no added core. ScholarGPT retrieval: initial CPG full-text search returned related works rather than exact title; DOI resolution then confirmed W1992114977. Native arXiv lookup confirmed 1006.4057v1; OMDoc DOI lookup confirmed W1494975459. OpenAlex labels OMDoc as conference-paper and gives misleading page fields; publisher identifies the 2006 book (LNAI 4180), which is the intended core reference.
- S11-R01: Fabian Yamaguchi, Nico Golde, Daniel Arp, Konrad Rieck (2014), *Modeling and Discovering Vulnerabilities with Code Property Graphs*, IEEE S&P, 590–604, [DOI](https://doi.org/10.1109/SP.2014.44), [author PDF](https://fabianyamaguchi.com/files/2014-ieeesp.pdf). Targeted text abstract/introduction, §IV A–D and Definition 3 (PDF p.4), §VII (PDF p.12); PDF p.4 screenshot inspected. Authors combine AST/CFG/PDG via common statement/predicate nodes, preserve AST order and control/data distinctions; original implementation limitations explicitly include static analysis, lack of expression interpretation and interprocedural analysis. No reproduction of security experiments or extraction pipeline. The fixture below is inspired by the separation of views, not a CPG implementation or vulnerability evaluation.
- S11-R02: Christoph Lange (2010), *Towards OpenMath Content Dictionaries as Linked Data*, [arXiv:1006.4057v1](https://arxiv.org/abs/1006.4057v1), [PDF](https://arxiv.org/pdf/1006.4057v1). Targeted abstract, §1, end of §2 (PDF p.5), §§3–4 (PDF pp.5–9). Screenshot for PDF p.6 failed. Author distinguishes symbol URIs, meaning descriptions, phrasebook translations and computationally usable definitions; warns that FMPs need not be definitions and that ordered trees need explicit representation in RDF. These are historical proposals/observations, not verified claims about current OpenMath standards or actual interoperability. No dictionary network, rewriting system or unit service executed.
- S11-R03: Michael Kohlhase (2006), *OMDoc – An Open Markup Format for Mathematical Documents [version 1.2]*, LNAI 4180, [publisher](https://doi.org/10.1007/11826095). Targeted [author's corrected online specification, 11 Aug 2009](https://www.omdoc.org/pubs/omdoc1.2.pdf), cover/version, Ch.2 opening (printed p.13), Ch.3 §3.2 and Fig.3.1 text (printed p.28, PDF p.44), plus [format overview](https://www.omdoc.org/format/). The online version explicitly records errata relative to the 2006 edition; no byte-equivalence claim. Screenshot p.44 failed; three-level classification and figure labels inspected via extracted text. No whole-book review, schema validation or proof calculus implementation.

R5 CS-01/03/04/12, CQ-11, PE-02/03/14/15/17/24/25/32 anchors as mapped in prior synthesis; reopened MF-02-06 (affine point vs interval), MF-14-08 (normalization profiles), MF-17-07 (definedness), MF-A-0013/0014/0032/0038/0054/0055 and I1/I2/S09 dispositions. Reuse earlier PE work rather than new full readings. SKG16 Pass 3's lexical binding, sign erasure and dimensional conformance witnesses are supplemental; not included in sixteen fixture count.

## 2. Five critical reading modes

| Mode | CPG | OpenMath CDs | OMDoc |
|---|---|---|---|
| LS2 | Which node correspondence permits merging distinct program views? Are possible paths executable under one input? | Does dereferencing a symbol supply a definition, just an asserted property, or executable semantics? | Does marking a theorem or theory relation provide a checked proof and valid interpretation? |
| LS4 | AST occurrence/order, CFG transitions, PDG control/data dependence, typed edge identity. | Symbol identifier, dictionary/context, formal mathematical property versus definition, phrasebook mapping. | Object, statement and theory levels; symbol imports/morphisms, proof and informal content. |
| LS5 | Source → separate typed views → aligned occurrence carrier → scoped query → independent behavior evidence. | Notation → bound symbol and ordered object → explicit dictionary definition/property → conditional translation and computation. | Object → statement with context → theory structure; keep source document occurrence and proof/observation distinct. |
| LS8 | §IV Definition 3 unions relations/functions; compatibility of shared occurrence IDs and property values must be established, not inferred from equal labels. §VII disclaims general runtime guarantees. | §§2–3 FMPs may express properties rather than definitions; cannot rewrite arbitrary equations merely because marked formal. | §3.2 classifies representation levels, not automatic soundness or scientific truth. The corrected online version is not silently treated as the original edition. |
| LS9 | Fixed language, source/version, extractor soundness and role/edge distinctions; feasible execution independently checked. | Fixed dictionary/version, symbol/binding/arity/ordered operands, domains and partiality; qualified phrasebook/evaluator. | Explicit theory/logic, assumption context, proof obligations, source occurrence and independent domain verifier. |

Critical questions: (i) what exact extraction and version correspondence makes typed views share the same occurrence? (ii) what licences definition expansion or a solver operation, including its definedness and units? (iii) what additional evidence establishes the actual system/model premise rather than merely the conditional theorem? No answer inferred from document markup alone.

## 3. Shared contract, two mappings, separate authority

Proposed common research envelope (not a new storage schema): immutable source reference and occurrence ID (snapshot, span, coordinate convention); language/profile and domain; typed semantic object with ordered roles, resolved bindings, theory/context and version; claim and relation kind; grouped premises/assumptions; checker/proof/trace/solver receipt with exact target and status; origin, coverage, currentness, eligibility and authority. Each domain supplies its own interpretation and verifier. The graph carrier may encode the envelope and index relations; it does not define truth, unit conversion, code behavior or permission. No generic edge called 'implies' substitutes for a licensed inference. Use signed evidence/conflict handling B1–B3; conditional status, unknown and HOLD are not falsity or arbitrary negation. Reuse MF-A-0008/0013/0014/0015/0017/0019/0022/0032/0038/0053/0054/0055/0060/0062/0069/0102.

CPG-inspired mapping: one tiny JS function solve2, manually declared subset of AST/CFG/data/control records, aligned by named source occurrence, with exact substring spans against function source. These are distinct typed edge occurrences even for same endpoints. Ordered application roles 0..5 with bound argument names and values. Sorting transport rows by explicit role preserves arguments; duplicate/missing role fails; altered role/value binding may corrupt meaning. This uses a small declared map and substring checks, not a general AST parser or validated CPG extractor. C02 binding discriminator is abstract name/context equality, not actual language-wide name resolution. Runtime branch markers returned by executed function are local observations, not an independently instrumented CFG completeness proof. Program and perturbations use small exactly representable integer operands; numerator/denominator retained, no floating-point stability guarantee.

Scientific mapping: one restricted equality grammar admits exactly whitespace-normalized Ku=f and f=Ku; fixed theory mechanics-v1, operator matrix-vector-multiply, ordered K/u, equality and distinct f binding. Canonical equality compares unordered *sides* solely because equality is symmetric in this theory; it does not commute multiplication or merge source occurrence identities. Binding identity contains domain, scope and name. The parser is deliberately a whitelist, not an OpenMath/OMDoc/LaTeX parser; rejecting uK or K^u means unsupported in this profile, not a universal mathematical judgment. Units registry: all displacement components length, all loads force, stiffness entries force/length; no rotational/mixed DOF or affine temperatures. The earlier affine quantity distinction MF-02-06 is relevant for future general units but not implemented here.

### 3.1 Exact 2x2 arithmetic and premise separation

Declare over rationals (also valid over reals), homogeneous two translational DOFs, fixed basis and ordering:
K=[[2,1],[1,3]] N/m, f=[4,7] N. K is symmetric and positive definite (leading principal minors 2 and 5), but the solver theorem needs only det(K) nonzero. No claim these are assembled FEM data, boundary conditions, material properties or empirical observations. The independent elimination oracle uses 2u1+u2=4, u1+3u2=7: double second equation minus first gives 5u2=10, so u2=2 and u1=1. The executed function gives numerators (5,10), denominator 5. Residual exactly (0,0) N.

General 2x2 matrix [[a,b],[c,d]], RHS (p,q). With D=ad-bc, D≠0, numerator n=(dp-bq,aq-cp). Direct multiplication gives Kn=(Dp,Dq) by cancellation; hence n/D solves. If K invertible, any two solutions differ by v with Kv=0, hence v=0. For exact arithmetic and same K,f, zero residual is equivalent to being a solution; invertibility is needed for uniqueness, not for residual equivalence. Swapped vector (2,1) gives r=Ku−f=(1,−2) N, rejected. Replaying a bounded implementation does not prove that all machine arithmetic follows the algebraic formulas, or that a physically chosen K/f are appropriate. For floating approximation, r=K(u_hat−u) and ||u_hat−u||≤||K^−1||·||r|| under a compatible induced norm and fixed invertible K; no quantitative condition estimate or tolerance chosen.

### 3.2 Singular guard and countermodel to hidden premises

Perturb the same fixture to K_s=[[1,1],[1,1]], f_s=(2,2). det=0, but u=(0,2) and (1,1) both give zero residual; the inverse-based routine returns SINGULAR. This is a countermodel to 'Ku=f entails K invertible' and to 'inverse operation unavailable entails no solution'. More generally if Ku0=f, solution set is u0+ker K, by subtracting or adding a null vector. For a square singular matrix over a field with nontrivial kernel, a consistent system has multiple solutions (infinitely many over rationals/reals); if inconsistent there is no particular solution. We have not implemented a singular-system solver or established consistency for every singular K. Distinguish SINGULAR, INCONSISTENT, MULTIPLE_SOLUTIONS and UNSUPPORTED. Factual invertibility of a real assembled matrix remains a premise needing independently verified evidence.

### 3.3 Unit/coordinate transport

For numerical coordinates with invertible diagonal unit conversion maps D_u and D_f, let u=D_u u', f=D_f f'. Then Ku=f iff (D_f^−1 K D_u)u'=f'. This is a commuting representation transformation with same physical quantities and declared coordinate roles, not mere dimension equality. Here mm coordinates u'=(1000,2000), D_u=I/1000, D_f=I. Either normalize to meters or transform K'=K/1000 numerically in N/mm. Exact numerator check K(1000,2000)^T−1000 f=0; ignoring scale is rejected. Compatible dimensions do not imply correct equation, coefficient, binding or model. Unsupported affine conversions and heterogeneous DOFs deferred. The formula is our algebraic reconstruction, not a claim that Lange/OMDoc provides a verified universal converter.

### 3.4 I3 conditional versus factual handoff

The implication: invertible(K) ∧ solves(K,u,f) entails u=K^−1 f in the chosen field. The checked theorem does not establish invertible(K_actual), source identity, or factual adequacy of the actual physical model. S07 is a concrete admissible countermodel when hidden invertibility omitted; S05 with no derivation stays UNKNOWN; S08 conditional vs synthetic supported vs actual physical UNKNOWN vs wrong theory HOLD. Software C03/C08 distinguish static control relations and observed behavior, C06 implementation counterexample, C07 stale witness. Reopened S09 outcome table: X03 valid import chain but unsupported CALLS inference HOLD; X04 missing checked premise HOLD; X01 old receipt HOLD; A05 grouped readiness support within fixture; M05/M06 explicitly unverified hypotheses. This reuses existing S09 mock results, not new model calls. I1 relation-kind distinction and I2 exact finite positive ground profile preserved. No new proof calculus, cross-kind path promotion, fact authority, or broad causal/empirical inference.

## 4. Executed finite reference

Sixteen named checks exactly, eight per mapping, one software specimen and one 2x2 base system plus singular, unit, ordering, identity, proof and source perturbations. No separate SKG or S09 fixture count. Independent elimination and direct residual checks differ algorithmically from the inverse-based routine. The hand-authored expected outcome table and mapping checks are internal reference, not independent reviewer or external parser. Span offsets use JS UTF-16 code units within pinned local strings; exact match is only a witness of local text, not semantic validity or real source authenticity. The small disposition function takes stipulated checker/assumption flags; it exercises decision separation, not verification of arbitrary proof objects, security or physical observations. No real FEM solver, LaTeX rendering, production parser or actual authority exercised.

| ID | Discriminator | Actual | Detail |
|---|---|---|---|
| C01 | Exact source and typed edge occurrence mapping | PASS | Both CFG and CONTROL occurrences retained; source spans checked |
| C02 | Same name different binding | PASS | Domain and scope qualify names; glyph equality insufficient |
| C03 | Guard and actual branch trace | PASS | Static zero branch exists but was not executed in base run |
| C04 | Role-preserving ordered argument reconstruction | PASS | Graph record order independent; role permutation corrupts input correspondence |
| C05 | Actual solver result and independent elimination | PASS | Executed solver agrees with independently derived elimination and exact residual |
| C06 | Wrong implementation output counterexample | PASS | Swapped result [2,1] rejected, residual [1,-2] N |
| C07 | Stale software receipt refusal | PASS | Identical bytes do not establish currentness |
| C08 | Unlicensed promotion from structure to behavior | PASS | No execution receipt for zero branch in base input; no universal negative |
| S01 | Equivalent notation in fixed theory | PASS | Equality symmetry gives same interpreted relation, not same expression occurrence |
| S02 | Theory-specific symbol binding | PASS | Identical glyphs with distinct theory-qualified bindings not merged |
| S03 | Unit compatibility and scale conversion | PASS | 1000/2000 mm must be normalized to 1/2 m; wrong dimension and ignored scale rejected |
| S04 | Unsupported operator rejection | PASS | Outside chosen grammar; not asserted mathematically false |
| S05 | Missing derivation stays unknown | PASS | Equation occurrence is not a checked proof or computation |
| S06 | Invalid source reference refused | PASS | Span must resolve exactly in pinned source |
| S07 | Singular consistent countermodel | PASS | Ku=f holds for two different u while det K=0; singular guard not infeasibility |
| S08 | Conditional model claim versus factual admission | PASS | Proof and actual premises distinct; no physical evidence or cross-scope admission |

Replay (deterministic JavaScript, Node.js compatible, no dependencies or RNG). Executed twice on 2026-12-09 with all sixteen checks passing both times; this is the second executed version. Return includes exact mapping/source receipts and evidence.

```js
function replayS11(){
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),ok=(v,m)=>{if(!v)throw Error(m)};
 function solve2(a,b,c,d,p,q){
   const det=a*d-b*c;
   if(det===0)return {status:"SINGULAR",trace:["det","zero","return"]};
   return {status:"SOLVED",numerator:[d*p-b*q,a*q-c*p],denominator:det,trace:["det","nonzero","return"]};
 }
 const K=[[2,1],[1,3]],f=[4,7],singular=[[1,1],[1,1]],sf=[2,2];
 const args=[...K[0],...K[1],...f],result=solve2(...args);
 const source=solve2.toString(),equation="K u = f",version="fixture-v1";
 const texts={code:source,science:equation};
 const span=(kind,s)=>{let start=texts[kind].indexOf(s);ok(start>=0,"missing source span");return {kind,version,start,end:start+s.length,text:s}};
 const validSpan=r=>r.version===version&&Object.hasOwn(texts,r.kind)&&Number.isInteger(r.start)&&Number.isInteger(r.end)&&r.start>=0&&r.end>r.start&&r.end<=texts[r.kind].length&&texts[r.kind].slice(r.start,r.end)===r.text;
 const binding=(domain,scope,name)=>[domain,scope,name];
 const call={id:"call:solve2",type:"application",scope:"code:solve2",operator:"solve2",args:["a","b","c","d","p","q"].map((n,i)=>({role:i,binding:binding("code","solve2",n),value:args[i]}))};
 const codeGraph={nodes:["det","guard","singularReturn","solvedReturn"],edges:[
 {id:"ast1",type:"AST",from:"guard",to:"singularReturn",role:0},
 {id:"cfg1",type:"CFG",from:"det",to:"guard",condition:"always"},
 {id:"cfg2",type:"CFG",from:"guard",to:"singularReturn",condition:"zero"},
 {id:"cfg3",type:"CFG",from:"guard",to:"solvedReturn",condition:"nonzero"},
 {id:"pdg1",type:"DATA",from:"det",to:"guard",binding:binding("code","solve2","det")},
 {id:"pdg2",type:"CONTROL",from:"guard",to:"singularReturn",condition:"zero"},
 {id:"pdg3",type:"CONTROL",from:"guard",to:"solvedReturn",condition:"nonzero"}],
 spans:[span("code","const det=a*d-b*c;"),span("code","if(det===0)"),span("code","numerator:[d*p-b*q,a*q-c*p]")]};
 const decodeArgs=rows=>{if(rows.length!==6||!eq(rows.map(r=>r.role).sort((a,b)=>a-b),[0,1,2,3,4,5]))return null;return [...rows].sort((a,b)=>a.role-b.role).map(r=>r.value)};
 const residualNumerator=(matrix,rhs,n,den)=>matrix.map((row,i)=>row[0]*n[0]+row[1]*n[1]-rhs[i]*den);
 const zero=x=>x.every(v=>v===0);
 const y=(2*f[1]-f[0])/(2*K[1][1]-K[0][1]),x=(f[0]-y)/K[0][0],oracle=[x,y];
 const parseEq=(s,theory="mechanics-v1")=>{
  const z=s.replace(/\s+/g,"");
  const Kb=binding("science",theory,"K"),ub=binding("science",theory,"u"),fb=binding("science",theory,"f");
  const product={op:"matrix-vector-multiply",ordered:[Kb,ub]},rhs={op:"symbol",binding:fb};
  if(z==="Ku=f")return {op:"equals",sides:[product,rhs]};
  if(z==="f=Ku")return {op:"equals",sides:[rhs,product]};
  return null;
 };
 const canonical=tree=>tree?.op==="equals"?tree.sides.map(s=>JSON.stringify(s)).sort():null;
 const sciAST=parseEq(equation),sourceEq=span("science",equation);
 const units={"N/m":{dim:[1,0,-2],scale:1},"m":{dim:[0,1,0],scale:1},"mm":{dim:[0,1,0],scale:1/1000},"N":{dim:[1,1,-2],scale:1},"s":{dim:[0,0,1],scale:1}};
 const compatible=(ku,uu,fu)=>!!units[ku]&&!!units[uu]&&!!units[fu]&&eq(units[ku].dim.map((v,i)=>v+units[uu].dim[i]),units[fu].dim);
 const mm=[1000,2000],mmResidual=residualNumerator(K,f,mm,1000);
 function disposition({sourceRef,scope,requestScope,checked,assumptionsKnown,claimType}){
  if(!validSpan(sourceRef)||scope!==requestScope)return "HOLD";
  if(!checked)return "UNKNOWN";
  if(claimType==="physical")return "UNKNOWN";
  if(!assumptionsKnown)return "CONDITIONAL";
  return "SUPPORTED_IN_FIXTURE";
 }
 const base={sourceRef:sourceEq,scope:"mechanics-v1",requestScope:"mechanics-v1",checked:true,assumptionsKnown:true,claimType:"model"};
 const swapped=[...result.numerator].reverse(),badOrder=call.args.map(r=>({...r,value:r.role===4?7:r.role===5?4:r.value}));
 const badResult=solve2(...decodeArgs(badOrder));
 const sing=solve2(...singular[0],...singular[1],...sf);
 const sA=residualNumerator(singular,sf,[0,2],1),sB=residualNumerator(singular,sf,[1,1],1);
 const cases=[
 ["C01","Exact source and typed edge occurrence mapping",codeGraph.spans.every(validSpan)&&new Set(codeGraph.edges.map(e=>e.id)).size===codeGraph.edges.length&&codeGraph.edges.every(e=>codeGraph.nodes.includes(e.from)&&codeGraph.nodes.includes(e.to))&&codeGraph.edges.some(e=>e.type==="CFG"&&e.from==="guard"&&e.to==="singularReturn")&&codeGraph.edges.some(e=>e.type==="CONTROL"&&e.from==="guard"&&e.to==="singularReturn"),"Both CFG and CONTROL occurrences retained; source spans checked"],
 ["C02","Same name different binding",!eq(binding("code","solve2","u"),binding("science","mechanics-v1","u"))&&!eq(binding("code","solve2","a"),binding("code","caller","a")),"Domain and scope qualify names; glyph equality insufficient"],
 ["C03","Guard and actual branch trace",result.status==="SOLVED"&&eq(result.trace,["det","nonzero","return"])&&codeGraph.edges.some(e=>e.type==="CFG"&&e.condition==="zero")&&!result.trace.includes("zero"),"Static zero branch exists but was not executed in base run"],
 ["C04","Role-preserving ordered argument reconstruction",eq(decodeArgs([...call.args].reverse()),args)&&decodeArgs([...call.args.slice(0,5),call.args[0]])===null&&!zero(residualNumerator(K,f,badResult.numerator,badResult.denominator)),"Graph record order independent; role permutation corrupts input correspondence"],
 ["C05","Actual solver result and independent elimination",result.denominator===5&&eq(result.numerator,[5,10])&&eq(result.numerator.map(n=>n/result.denominator),oracle)&&zero(residualNumerator(K,f,result.numerator,result.denominator)),"Executed solver agrees with independently derived elimination and exact residual"],
 ["C06","Wrong implementation output counterexample",!zero(residualNumerator(K,f,swapped,result.denominator))&&eq(residualNumerator(K,f,swapped,result.denominator),[5,-10]),"Swapped result [2,1] rejected, residual [1,-2] N"],
 ["C07","Stale software receipt refusal",!validSpan({...codeGraph.spans[0],version:"fixture-v0"})&&disposition({...base,sourceRef:{...codeGraph.spans[0],version:"fixture-v0"},scope:"code:solve2",requestScope:"code:solve2"})==="HOLD","Identical bytes do not establish currentness"],
 ["C08","Unlicensed promotion from structure to behavior",codeGraph.edges.some(e=>e.type==="CFG"&&e.condition==="zero")&&disposition({...base,sourceRef:codeGraph.spans[1],scope:"code:solve2",requestScope:"code:solve2",checked:false})==="UNKNOWN","No execution receipt for zero branch in base input; no universal negative"],
 ["S01","Equivalent notation in fixed theory",sciAST!==null&&eq(canonical(sciAST),canonical(parseEq("f = K u")))&&!eq(sciAST,parseEq("f = K u")),"Equality symmetry gives same interpreted relation, not same expression occurrence"],
 ["S02","Theory-specific symbol binding",!eq(canonical(sciAST),canonical(parseEq("K u = f","other-theory"))),"Identical glyphs with distinct theory-qualified bindings not merged"],
 ["S03","Unit compatibility and scale conversion",compatible("N/m","m","N")&&compatible("N/m","mm","N")&&!compatible("N/m","s","N")&&zero(mmResidual)&&!zero(residualNumerator(K,f,mm,1)),"1000/2000 mm must be normalized to 1/2 m; wrong dimension and ignored scale rejected"],
 ["S04","Unsupported operator rejection",parseEq("K^u=f")===null&&parseEq("uK=f")===null,"Outside chosen grammar; not asserted mathematically false"],
 ["S05","Missing derivation stays unknown",disposition({...base,checked:false})==="UNKNOWN","Equation occurrence is not a checked proof or computation"],
 ["S06","Invalid source reference refused",validSpan(sourceEq)&&!validSpan({...sourceEq,end:sourceEq.end-1})&&disposition({...base,sourceRef:{...sourceEq,end:sourceEq.end-1}})==="HOLD","Span must resolve exactly in pinned source"],
 ["S07","Singular consistent countermodel",sing.status==="SINGULAR"&&eq(sing.trace,["det","zero","return"])&&zero(sA)&&zero(sB)&&!eq([0,2],[1,1]),"Ku=f holds for two different u while det K=0; singular guard not infeasibility"],
 ["S08","Conditional model claim versus factual admission",disposition({...base,assumptionsKnown:false})==="CONDITIONAL"&&disposition(base)==="SUPPORTED_IN_FIXTURE"&&disposition({...base,claimType:"physical"})==="UNKNOWN"&&disposition({...base,requestScope:"other-theory"})==="HOLD","Proof and actual premises distinct; no physical evidence or cross-scope admission"]
 ].map(([id,test,pass,detail])=>({id,test,pass,detail}));
 ok(cases.length===16&&cases.filter(c=>c.id.startsWith("C")).length===8&&cases.every(c=>c.pass),"S11 check failed");
 return {K,f,result,oracle,codeGraph,call,sciAST,sourceEq,mmResidual,mutantResidualNumerator:residualNumerator(K,f,swapped,result.denominator),singular:{K:singular,f:sf,status:sing.status,witnesses:[[0,2],[1,1]],residuals:[sA,sB]},cases};
}
console.log(JSON.stringify(replayS11(),null,2));
```

Actual result:
```json
{
  "K": [
    [
      2,
      1
    ],
    [
      1,
      3
    ]
  ],
  "f": [
    4,
    7
  ],
  "result": {
    "status": "SOLVED",
    "numerator": [
      5,
      10
    ],
    "denominator": 5,
    "trace": [
      "det",
      "nonzero",
      "return"
    ]
  },
  "oracle": [
    1,
    2
  ],
  "codeGraph": {
    "nodes": [
      "det",
      "guard",
      "singularReturn",
      "solvedReturn"
    ],
    "edges": [
      {
        "id": "ast1",
        "type": "AST",
        "from": "guard",
        "to": "singularReturn",
        "role": 0
      },
      {
        "id": "cfg1",
        "type": "CFG",
        "from": "det",
        "to": "guard",
        "condition": "always"
      },
      {
        "id": "cfg2",
        "type": "CFG",
        "from": "guard",
        "to": "singularReturn",
        "condition": "zero"
      },
      {
        "id": "cfg3",
        "type": "CFG",
        "from": "guard",
        "to": "solvedReturn",
        "condition": "nonzero"
      },
      {
        "id": "pdg1",
        "type": "DATA",
        "from": "det",
        "to": "guard",
        "binding": [
          "code",
          "solve2",
          "det"
        ]
      },
      {
        "id": "pdg2",
        "type": "CONTROL",
        "from": "guard",
        "to": "singularReturn",
        "condition": "zero"
      },
      {
        "id": "pdg3",
        "type": "CONTROL",
        "from": "guard",
        "to": "solvedReturn",
        "condition": "nonzero"
      }
    ],
    "spans": [
      {
        "kind": "code",
        "version": "fixture-v1",
        "start": 33,
        "end": 51,
        "text": "const det=a*d-b*c;"
      },
      {
        "kind": "code",
        "version": "fixture-v1",
        "start": 55,
        "end": 66,
        "text": "if(det===0)"
      },
      {
        "kind": "code",
        "version": "fixture-v1",
        "start": 151,
        "end": 178,
        "text": "numerator:[d*p-b*q,a*q-c*p]"
      }
    ]
  },
  "call": {
    "id": "call:solve2",
    "type": "application",
    "scope": "code:solve2",
    "operator": "solve2",
    "args": [
      {
        "role": 0,
        "binding": [
          "code",
          "solve2",
          "a"
        ],
        "value": 2
      },
      {
        "role": 1,
        "binding": [
          "code",
          "solve2",
          "b"
        ],
        "value": 1
      },
      {
        "role": 2,
        "binding": [
          "code",
          "solve2",
          "c"
        ],
        "value": 1
      },
      {
        "role": 3,
        "binding": [
          "code",
          "solve2",
          "d"
        ],
        "value": 3
      },
      {
        "role": 4,
        "binding": [
          "code",
          "solve2",
          "p"
        ],
        "value": 4
      },
      {
        "role": 5,
        "binding": [
          "code",
          "solve2",
          "q"
        ],
        "value": 7
      }
    ]
  },
  "sciAST": {
    "op": "equals",
    "sides": [
      {
        "op": "matrix-vector-multiply",
        "ordered": [
          [
            "science",
            "mechanics-v1",
            "K"
          ],
          [
            "science",
            "mechanics-v1",
            "u"
          ]
        ]
      },
      {
        "op": "symbol",
        "binding": [
          "science",
          "mechanics-v1",
          "f"
        ]
      }
    ]
  },
  "sourceEq": {
    "kind": "science",
    "version": "fixture-v1",
    "start": 0,
    "end": 7,
    "text": "K u = f"
  },
  "mmResidual": [
    0,
    0
  ],
  "mutantResidualNumerator": [
    5,
    -10
  ],
  "singular": {
    "K": [
      [
        1,
        1
      ],
      [
        1,
        1
      ]
    ],
    "f": [
      2,
      2
    ],
    "status": "SINGULAR",
    "witnesses": [
      [
        0,
        2
      ],
      [
        1,
        1
      ]
    ],
    "residuals": [
      [
        0,
        0
      ],
      [
        0,
        0
      ]
    ]
  },
  "cases": [
    {
      "id": "C01",
      "test": "Exact source and typed edge occurrence mapping",
      "pass": true,
      "detail": "Both CFG and CONTROL occurrences retained; source spans checked"
    },
    {
      "id": "C02",
      "test": "Same name different binding",
      "pass": true,
      "detail": "Domain and scope qualify names; glyph equality insufficient"
    },
    {
      "id": "C03",
      "test": "Guard and actual branch trace",
      "pass": true,
      "detail": "Static zero branch exists but was not executed in base run"
    },
    {
      "id": "C04",
      "test": "Role-preserving ordered argument reconstruction",
      "pass": true,
      "detail": "Graph record order independent; role permutation corrupts input correspondence"
    },
    {
      "id": "C05",
      "test": "Actual solver result and independent elimination",
      "pass": true,
      "detail": "Executed solver agrees with independently derived elimination and exact residual"
    },
    {
      "id": "C06",
      "test": "Wrong implementation output counterexample",
      "pass": true,
      "detail": "Swapped result [2,1] rejected, residual [1,-2] N"
    },
    {
      "id": "C07",
      "test": "Stale software receipt refusal",
      "pass": true,
      "detail": "Identical bytes do not establish currentness"
    },
    {
      "id": "C08",
      "test": "Unlicensed promotion from structure to behavior",
      "pass": true,
      "detail": "No execution receipt for zero branch in base input; no universal negative"
    },
    {
      "id": "S01",
      "test": "Equivalent notation in fixed theory",
      "pass": true,
      "detail": "Equality symmetry gives same interpreted relation, not same expression occurrence"
    },
    {
      "id": "S02",
      "test": "Theory-specific symbol binding",
      "pass": true,
      "detail": "Identical glyphs with distinct theory-qualified bindings not merged"
    },
    {
      "id": "S03",
      "test": "Unit compatibility and scale conversion",
      "pass": true,
      "detail": "1000/2000 mm must be normalized to 1/2 m; wrong dimension and ignored scale rejected"
    },
    {
      "id": "S04",
      "test": "Unsupported operator rejection",
      "pass": true,
      "detail": "Outside chosen grammar; not asserted mathematically false"
    },
    {
      "id": "S05",
      "test": "Missing derivation stays unknown",
      "pass": true,
      "detail": "Equation occurrence is not a checked proof or computation"
    },
    {
      "id": "S06",
      "test": "Invalid source reference refused",
      "pass": true,
      "detail": "Span must resolve exactly in pinned source"
    },
    {
      "id": "S07",
      "test": "Singular consistent countermodel",
      "pass": true,
      "detail": "Ku=f holds for two different u while det K=0; singular guard not infeasibility"
    },
    {
      "id": "S08",
      "test": "Conditional model claim versus factual admission",
      "pass": true,
      "detail": "Proof and actual premises distinct; no physical evidence or cross-scope admission"
    }
  ]
}
```

## 5. Repository-specific boundary and current evidence

Targeted read-only activation check at stage1/section-uuids 72d0246b18ea06031ce00721352e17188326babd; tree listing not truncated. Reopened [AE-33](https://github.com/snoopdock/Finite_element_analysis_project/blob/72d0246b18ea06031ce00721352e17188326babd/docs/audit-engine/AE-33-Formal-Audit-Engine-and-Future-Supervisor-Scope-Decision.md) §§1–5 and [AE-46 OI-07](https://github.com/snoopdock/Finite_element_analysis_project/blob/72d0246b18ea06031ce00721352e17188326babd/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md). Both preserve separate software and scientific acceptance. Audit may check parser/transformer/solver adapter contracts, not scientific correctness. Future Supervisor independently evaluates content/model/units/evidence. Shared carrier/operations, not shared acceptance policy.

Targeted publication contract and two implementation excerpts:
- [specs/contracts/semantic_publication_boundary_contract.yaml](https://github.com/snoopdock/Finite_element_analysis_project/blob/72d0246b18ea06031ce00721352e17188326babd/specs/contracts/semantic_publication_boundary_contract.yaml), blob a2b91769ab626ba293dbf0e74e71b11eb088dfaa. Explicit ownership graph identity vs publication occurrence vs IR and renderer; visible bounded selections and no scientific selection in renderer.
- [core/publication_semantics.py](https://github.com/snoopdock/Finite_element_analysis_project/blob/72d0246b18ea06031ce00721352e17188326babd/core/publication_semantics.py), blob 5b9c90e33ba35e326c3bee811d213154c75f01cc. Inspected opening and build_publication_graph_sections excerpt: view occurrence UUID5 derived separately, original concept/relationship IDs retained, selected endpoint subset and declared bounds. A view is not authoritative full graph coverage.
- [processing/document_model_to_latex_ir.py](https://github.com/snoopdock/Finite_element_analysis_project/blob/72d0246b18ea06031ce00721352e17188326babd/processing/document_model_to_latex_ir.py), blob 46d0522725f3939dabf04cf0820b9fc7b435779a. Inspected full short adapter: _project_child handles text/content, otherwise None; docstring says narrow first implementation, additional equation/citation/cross-reference objects need IR counterparts. This is an observed narrow profile, not proof this is the active publication path or that current equations are lost. Caller inventory, active L5/canonical publication census, source/IR equation identity and actual rendering correspondence remain prerequisites before any transfer. Retain lead in CRB-004/MRB-010 and refer OI-07, not open or modify official OI from research. No stage1 writes or tests.

## 6. MF and residuals

Three new individually typed PENDING candidates MF-A-0105..0107: guarded 2x2 formula/residual correspondence, singular consistent solution family, invertible linear unit-coordinate transport. Reuse existing MF-A-0013/0014/0015/0017/0032/0038/0053/0054/0055/0060/0062/0069/0092/0102 instead of duplicating general binding, graph grouping, source/currentness, proof and domain admission statements. Prior 104 active and 452 historical groups unchanged. All proof sketches are scoped algebraic derivations, not independent qualification or engine/solver admission.

CRB-004 general program equivalence and universal cross-domain content, CRB-002 arbitrary ontology/mapping alignment, MRB-010 actual source and projection correspondence remain pending/deferred beyond selected research. MRB-004 numerical tolerances/conditioning/calibration only with declared consumer and precision model. No full CPG extraction, OpenMath/OMDoc interoperability, scientific unit ontology, proof checker or Supervisor software activated; no essential actual implementation obligation waived. Reuse MRB-007/CRB-005 live LLM work deferred under S09. Reassess after S12 for selected engineering subset; S00 remains separate.

**S11 ACCEPTED_WITHIN_SCOPE; S03-I/I3 ACCEPTED_WITHIN_SCOPE.** Three prescribed targeted source examinations, 16/16 named reference controls, independently derived exact solution, singular and source/authority adverse witnesses, existing S09 typed proposal checks reused, three pending MF candidates. I1/I2/I3 bounded research dispositions complete for S03-I annex; no production readiness or independent proof qualification. S10 next on owner continuation; S12 afterward. Stop.
