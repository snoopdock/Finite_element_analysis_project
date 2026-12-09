# S03/I2-LR1 — Finite positive inference, groundedness and verification authority

**Date:** 2026-12-09. **Disposition:** ACCEPTED_WITHIN_SCOPE — bounded research-only S03 core and I2. I3 remains pending, shared with S09/S11. Owner authorized R5 continuation with ScholarGPT LS2/4/5/8/9, small corpus, finite scope and no implementation. Pinned main 6c2c43c04319fc66bde370346033b3e3ca1a4ef3; read-only stage1 baseline bcd8c3a6aae4ca2124458e681063a1265962b212. S00 and implementation not activated. No new graph carrier, engine, dependency, workflow, official OI disposition or policy change. No claim independent mathematical qualification.

## 1. Selection and evidence manifest
Retain two approved R5 core publications, no extra mandatory reading. ScholarGPT OpenAlex queries 2026-12-09: "RDF 1.1 Semantics Hayes Patel-Schneider 2014" (first 5 of reported 293; related works, no exact record), "Bogaerts Jakubowski Fixpoint Semantics for Recursive SHACL" (first 5 of 29; exact W3199257618, DOI 10.4204/eptcs.345.14, 2021-09-17). Counts not screened studies; no broad literature expansion. W3C direct normative specification retained rather than replace with a related paper. No independent replication; paper discusses framework, not performance benchmark.

| Source | Bibliography | Actual source scope |
|---|---|---|
| S03-R01 | Patrick J. Hayes and Peter F. Patel-Schneider (eds.), RDF 1.1 Semantics, W3C Recommendation, 25 February 2014. [Dated version](https://www.w3.org/TR/2014/REC-rdf11-mt-20140225/). | Direct HTML at W3C: introduction and conformance, §§3,4,5.1–5.3,7.2.1,8.1,9/9.2,10, App A/B selected substantive excerpts; read current rdf11-mt URL and dated version for §9.2. Not all Appendix C proofs or entire standard; no implementation conformance. Errata index checked for "stronger"/"9.2", no matches returned, not exhaustive errata adjudication. |
| S03-R02 | Bart Bogaerts and Maxime Jakubowski (2021), Fixpoint Semantics for Recursive SHACL, EPTCS 345,41–47, [DOI](https://doi.org/10.4204/eptcs.345.14), [7-page proceedings PDF](https://arxiv.org/pdf/2109.08285). | Primary extracted PDF §§1–6, targeted pp41–46: syntax, Tables1–3, AFT definitions, Theorem4.1, Def4.2, Ex4.3, Thm5.1/5.4 and Ex5.5. Author-hosted manuscript also opened, [copy](https://www.bartbogaerts.eu/articles/2021/006-ICLP-RecursiveSHACL/RecursiveSHACL.pdf), differs in pagination/header; not byte-collated. Three attempted PDF screenshots (arXiv indices2,3; author index3) failed. Not visually confirmed, no digest or proof reconstruction of all AFT metatheorems. |

## 2. S03-R01 — LS2/4/5/8/9
**LS5:** Interpretation and regime definitions → graph truth and existential blank nodes → datatype interpretation → RDF/RDFS extensions → entailment patterns and closure with explicit scope. 
**LS4:** distinction between graph syntax, interpretation and satisfaction; stronger regime restricts models and may license additional entailment. Simple entailment has interpolation/subgraph-instance criterion; ground conclusion reduces to triple subset. RDFS subproperty/subclass relations specifically transitive/reflexive on appropriate categories, not generic relation laws. Blank nodes indicate existence, not an identified source object. Validation-purpose requirements differ from truth preservation.
**LS2:** (1) Does graph traversal establish entailment? Only when the declared operation and semantics warrant it. (2) Does exhausting some rules establish complete entailment? Not unless rule inventory and representation are complete for exact query profile. (3) Does existential satisfaction establish named evidence or absence as false? No; scope, model witness and actual evidence distinct.
**LS8:** §9.2 text reverses entailment implication even while asserting stronger RDFS and giving a contrary example. By definitions, same D and admissible syntax, K_RDFS⊆K_RDF gives RDF entailment⇒RDFS entailment, not converse. Dated and unversioned pages both show discrepancy. Do not silently inherit reversed direction; no formal erratum confirmation. App A first rule procedure sound but incomplete; generalized syntax with consistency and specified minimal datatype set yields stated completeness. Do not transfer entire result to custom graph. Ill-typed literal may yield unsatisfiable extended graph; no explosion into accepted findings. §10 names of graphs not necessarily denotations of graphs. No claim about RDF 1.2 or present-day libraries.
**LS9:** aligned vocabulary, admissible syntax, model class, datatype recognition and consistency, full rule inventory and exact query scope. Grounded evidence from actual source is separate from semantic satisfaction. 
**Extraction:** MF-A-0039/40/42/44/45; prior MF-A-0001/0012 retained. Mathematical transfer restricted to ground positive profile, not general RDF conformance.

## 3. S03-R02 — LS2/4/5/8/9
**LS5:** formalized shape rules and targets (§2) → complete lattices and approximation (§3) → semantic operator/approximator and model/validation alternatives (§4) → correspondence with prior semantics and level mappings (§5) → foundations for future validators. 
**LS4:** fixed graph interpretation expanded by shape extensions; recursive definitions can have multiple supported fixpoints. Truth order and precision order distinct. Consistent intervals lower⊆upper yield true/false/unknown, not conflicting four-state evidence. Stable/well-founded choices motivated by groundedness; self-definition s←s need not confer membership. Target validation separate from shape definition. Cautious/brave quantification and unknown handling depend on chosen semantics.
**LS2:** (1) Does fixedpoint existence ensure groundedness? No; self-rule permits arbitrary supported sets, least positive closure excludes unsupported claims. (2) Does a finite graph guarantee unique recursive semantics? No; source Ex4.3 reports alternative supported models, KK unknowns and a grounded stable/well-founded outcome. (3) Does the paper establish complete validator correctness? No; Theorem5.4 correspondence has shape-normal-form condition for converse; validation, operator, implementation and source authority separate.
**LS8:** §3 AFT definitions and §4 choice of truth order support positive least-closure pilot. Theorem4.1 asserts consistent approximator. Extracted Table3 uses ≤_t u in false branch for ≥n E.φ, despite f≤_t u≤_t t. One definitely false successor and n=1 yields u by extracted formula though exact two-valued result f; suggests reversed inequality (correct possible-true count uses ≥_t u). Same wording in author-hosted search excerpt; screenshot attempts failed, so flag transcription/typesetting anomaly and conditional mathematical failure, not confirmed printed error or invalidation of full framework. Def4.2 printed quantifier order for brave validation (some model for every target) can be read per-target or one common model; no adjudication here; use explicit scope in future validation. §5.4 reverse correspondence limited to normal form, no generalized claim. Ex4.3/5.5 reported, not replicated; no empirical epidemiological use. No full AFT implementation or proof of the paper's theorems.
**LS9:** fixed graph/vocabulary and definitions, chosen order, consistent intervals, exact shape evaluation, declared validation quantifiers, level mappings and normal-form restrictions. Positive finite fragment avoids nonmonotone issues by excluding negation and existential generation; no general nonmonotonic semantics selected.
**Extraction:** MF-A-0041/42/43/44/46 and MF-A-0002 central proof obligation. Analytic threshold discriminator retained for S04; not an extra fixture or adopted cardinality engine.

## 4. Read-only repository correspondence checkpoint
Effective development branch stage1/section-uuids pinned bcd8c3a6aae4ca2124458e681063a1265962b212, inspected actual graph_engine/model/semantic_graph.py (blob b174b838bec42b8a34f721afc0b52ee8824dd975) excerpt and audit_engine/semantic_audit/core/semantic_graph.py (blob 6063ec2487423089c7e08af7b37ef72d6370f3ad) re-export. Canonical model declares directed attributed multigraph, unique node IDs, no dangling endpoints through add methods, open relation vocabulary, permits parallel/self edges. No explicit edge-ID field in displayed SemanticEdge; identity preservation through metadata/occurrence encoding is future correspondence obligation, not a finding of defect. This does not prove all constructor paths, serialization, adapter or caller integrity. Read AE-46-Operational-Improvement-Backlog.md selected R4.06–08 / GLB-OI-22,23 (blob 7e9a4f564a163608eeee5f410e2882fcc85c2b5d) and accepted ADR-036 full text: existing directed flow graph analysis → observation/evidence → obligation → verifier → immutable receipt → rule → finding. R4.06 specifies positive function-free range-restricted derivation and grounded least fixed point for positive SCCs; R4.07 lineage/invalidation; R4.08 validation vs ontology. Align research contract; no competing ledger or engine. Actual typed-rule DSL, verifier code/caller census and S00 integration are not established by this read. Full audit is gated, no current source findings or OI closure. This is a read-only checkpoint sufficient for bounded mathematical research, not repository acceptance.

## 5. Selected finite semantic and verification profile
One candidate: explicit finite typed ground positive definite Horn rules. Fixed finite constant domains and predicate signatures, no functions/existential heads, every head variable occurs in body; finite ground instantiation over declared constants. Research fixtures use explicitly constructed ground rule inventories, not a general schema compiler. Atom identity is typed token within profile, not unique-name assumption for external objects. Fix scope/version/profile, admitted seed S0⊆V and rules R with unique IDs, body P⊆V and head h∈V. Empty P allowed. Rules are admitted for mathematical calculation; external premise/rule authority is stipulated, not verified here. No negation, constraints, arithmetic, arbitrary quantification, existential generation, aggregate, equality theory or unlicensed cross-context composition. B1 separate signs and conflict quarantine before factual use; negative receipts are not ordinary negation-as-failure. A contradiction edge does not license transitive contradiction. Relation symmetry, reflexivity and transitivity only under explicitly selected semantics. For reachability use nonempty walk semantics, not zero-length closure; no rule inference of other relation kind.

**MF-A-0002 selected core proof sketch (pending independent qualification):** F(S)=S∪{h : (P,h)∈R and P⊆S}. F inflationary and monotone under subset inclusion. Starting S0, each strict iteration adds at least one atom, so at most |V∖S0| strict growth rounds and one detection round. Every R-closed superset of S0 contains each iterate by induction. At fixed point L, L is closed and is therefore least such superset. This also establishes least model in the exact positive ground propositional semantics; every model contains L, L is a model, so positive atomic consequence iff membership (MF-A-0040). This is a complete elementary argument within the stated fragment, not independent review or a qualification status promotion. No runtime claim for general solvers.

**Grounding and proof authority:** chosen derivations must have seed or empty-rule base and strict earlier-step support for all grouped premises; rule identities, exact target, scope, version and actual remaining hypotheses attached. A support DAG may select acyclic witnesses even if full rule dependency graph has cycles. For complete results require verified derivability of all claimed atoms AND closure under every admitted ground rule. Sound partial witness can survive cutoff; no saturation claim unless independently checked. Completed absence means no positive atomic derivation under exact complete inventory, not external false, negation, no possible proof in larger logic or factual admission. An unsupported closed superset is not least closure. Alternative reasons may lead to different checked traces with same answer; retain lineage and restore after withdrawal in B2, not this study. F04 clean rebuild only, no dynamic maintenance algorithm. Use exact receipt binding per I1; matching header alone insufficient, here checker inspects ground rule applications. Model membership and external grounding remain separate. 
**Query distinction:** EDGE(a,b) is declared base relation; REACH(a,b) follows via exact two rule schemas. Graph walk witness and grounded Horn proof correspond for this profile alone; no generic path→logical consequence. Graph Engine provides carrier/operations; Audit or future Supervisor owns domain acceptance. 
**Resource envelope:** 64 edge inventories over six non-self ordered pairs, two unary execution orders of one evaluator and one explicit path oracle per profile, 12 additional controls (not extra programs), no random expansion. At most 18 distinct tokens, 36 ground rules for reachability, 18−|S0| productive additions and one no-change full scan; path depth 3, at most 3 successors at each step. Explicit finite loops; no external calls during fixture computation. Control jobs at most 4 atom tokens and 2 rules except data/certificate comparisons. No performance benchmark or production runtime budget claim. Prior R5 limit 64+12, I2 shares these fixtures, not a new suite. One declared candidate, one recorded review round; mathematical anomalies analytical, not additional executions.

## 6. Executed finite reference checks
64 graph profiles +12 controls =76 heterogeneous outer cases. Every graph profile enumerates original edge walks of lengths1..3 as separately structured oracle (not closure evaluator); forward and reverse rule order yield same known set, both checked against full ground inventory and trace. Checker authored in same task; not independent third-party or formal prover. All passed. Summary: 336 reach endpoint pairs across profiles (sum, not unique pairs), 96 positive-length self reach pairs, 39 profiles with at least one cycle, max 9 novel reach atoms, max 3 forward full scans including detection. Exactly 64 input graphs, not 128 independent samples or 76 production tests. 
| Control | Discriminator | Result |
|---|---|---|
| F01 | Contradiction relation not transitive | PASS |
| F02 | Unsupported self-loop; supported fixed point not grounded | PASS |
| F03 | Unseeded mutual recursion versus seeded cycle | PASS |
| F04 | Seed removal clean rebuild, alternative support survives | PASS |
| F05 | Grouped AND versus alternative OR | PASS |
| F06 | Empty premise valid rule, no self-seeding | PASS |
| F07 | Cap retains valid partial proof but not saturation | PASS |
| F08 | Unsupported atom/rule, missing declared head, duplicate rule identity refused | PASS |
| F09 | Wrong target, rule, premise grouping or cyclic order refused | PASS |
| F10 | Scope and exact seed binding; invalid claimed result refused | PASS |
| F11 | Rule order invariant closure but not chosen proof trace | PASS |
| F12 | Closed superset alone does not certify leastness; complete absence not explicit negative | PASS |

Replay exact reference (documentation only):
```javascript
// Standalone S03/I2 research reference; no repository imports or production APIs.
// Explicit finite ground rule inventory. Abstract tokens, not actual source facts.
const ok=(b,msg="assertion")=>{if(!b)throw Error(msg)};
const sorted=x=>[...new Set(x)].sort();
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const copy=x=>JSON.parse(JSON.stringify(x));
const key="scope:k|snapshot:v1|profile:positive-ground-v1";
const rule=(id,body,head)=>({id,body:sorted(body),head});
const job=(V,S,R,scope=key)=>({V:sorted(V),S:sorted(S),R,scope});
const valid=j=>Array.isArray(j.V)&&Array.isArray(j.S)&&Array.isArray(j.R)&&typeof j.scope==="string"&&
 j.V.every(x=>typeof x==="string")&&j.S.every(x=>j.V.includes(x))&&new Set(j.R.map(r=>r.id)).size===j.R.length&&
 j.R.every(r=>typeof r.id==="string"&&Array.isArray(r.body)&&j.V.includes(r.head)&&r.body.every(x=>j.V.includes(x)));
// A deterministic bounded full-scan evaluator; cap counts novel atoms only.
// At most |V-S| additions and |V-S|+1 full scans (may stop earlier).
const run=(j,cap=j.V.length,reverse=false)=>{
 ok(valid(j)&&Number.isInteger(cap)&&cap>=0,"invalid job");
 const S=new Set(j.S),steps=[],R=reverse?[...j.R].reverse():j.R;
 let scans=0;
 for(;scans<=j.V.length-j.S.length;){
  scans++;let changed=false;
  for(const r of R){
   if(!S.has(r.head)&&r.body.every(x=>S.has(x))){
    if(steps.length>=cap)return {scope:j.scope,seeds:j.S,steps,known:sorted(S),stop:"CUTOFF",scans};
    S.add(r.head);steps.push({id:r.id,body:r.body,head:r.head});changed=true;
   }
  }
  if(!changed)return {scope:j.scope,seeds:j.S,steps,known:sorted(S),stop:"COMPLETE",scans};
 }
 throw Error("scan bound exceeded");
};
// Independent of run: no call to producer, no replay of its scan order.
// Check exact header/seed inventory, each rule application against admitted inventory,
// strict predecessor availability, and claimed result equality. Closure check is separate.
const verify=(j,c)=>{
 if(!valid(j)||c.scope!==j.scope||!eq(c.seeds,j.S)||!Array.isArray(c.steps)||!Array.isArray(c.known))return {sound:false,saturated:false};
 const seen=new Set(j.S),rules=new Map(j.R.map(r=>[r.id,r]));
 for(const t of c.steps){
  const r=rules.get(t.id);
  if(!r||!eq(t.body,r.body)||t.head!==r.head||seen.has(t.head)||!t.body.every(x=>seen.has(x)))return {sound:false,saturated:false};
  seen.add(t.head);
 }
 if(!eq(sorted(seen),c.known))return {sound:false,saturated:false};
 return {sound:true,saturated:j.R.every(r=>!r.body.every(x=>seen.has(x))||seen.has(r.head))};
};
const complete=(j,c)=>{const a=verify(j,c);return a.sound&&a.saturated&&c.stop==="COMPLETE"};
const C=["a","b","c"];
const E=(a,b)=>"EDGE:"+a+":"+b, R=(a,b)=>"REACH:"+a+":"+b;
const pairs=C.flatMap(a=>C.map(b=>[a,b]));
const possible=pairs.filter(([a,b])=>a!==b);
const V=pairs.flatMap(([a,b])=>[E(a,b),R(a,b)]);
const rules=[...pairs.map(([a,b])=>rule("base:"+a+b,[E(a,b)],R(a,b))),...C.flatMap(a=>C.flatMap(b=>C.map(c=>rule("trans:"+a+b+c,[R(a,b),R(b,c)],R(a,c)))))];
const graphJob=edges=>job(V,edges.map(([a,b])=>E(a,b)),rules);
// Path oracle: enumerate all nonempty walks of lengths 1..3 using original edges.
// No rule firing, no closure of REACH relation. Shortest nonempty witness <=3.
const paths=edges=>{
 const out=new Set();
 const walk=(start,end,remaining)=>{if(!remaining)return;for(const [a,b] of edges)if(a===end){out.add(R(start,b));walk(start,b,remaining-1)}};
 C.forEach(a=>walk(a,a,C.length));
 return sorted(out);
};
const profiles=Array.from({length:64},(_,mask)=>{
 const es=possible.filter((_,i)=>mask&(1<<i)),j=graphJob(es);
 const a=run(j),b=run(j,j.V.length,true),oracle=paths(es);
 const found=a.known.filter(x=>x.startsWith("REACH:"));
 return {mask,edges:es.length,reach:found.length,loops:C.filter(x=>found.includes(R(x,x))).length,steps:a.steps.length,scans:a.scans,pass:eq(found,oracle)&&eq(a.known,b.known)&&complete(j,a)&&complete(j,b)&&a.steps.length<=j.V.length-j.S.length&&a.scans<=j.V.length-j.S.length+1};
});
const small=(S,R,V=["p","q","h","z"])=>job(V,S,R);
const jAnd=small(["p"],[rule("and",["p","q"],"h")]),jOr=small(["p"],[rule("p",["p"],"h"),rule("q",["q"],"h")]);
const chain=small(["p"],[rule("first",["p"],"q"),rule("second",["q"],"h")]);
const c=run(chain);
const cases=[
["F01","Contradiction relation not transitive",()=>{const j=job(["C:a:b","C:b:c","C:a:c"],["C:a:b","C:b:c"],[]);return complete(j,run(j))&&!run(j).known.includes("C:a:c")}],
["F02","Unsupported self-loop; supported fixed point not grounded",()=>{const j=small([],[rule("self",["p"],"p")]);return complete(j,run(j))&&run(j).known.length===0&&j.R.every(r=>!r.body.every(x=>["p"].includes(x))||["p"].includes(r.head))}],
["F03","Unseeded mutual recursion versus seeded cycle",()=>{const rs=[rule("pq",["p"],"q"),rule("qp",["q"],"p")],a=small([],rs),b=small(["p"],rs);return eq(run(a).known,[])&&eq(run(b).known,["p","q"])&&complete(a,run(a))&&complete(b,run(b))}],
["F04","Seed removal clean rebuild, alternative support survives",()=>{const rs=[rule("a",["p"],"h"),rule("b",["q"],"h")],all=small(["p","q"],rs),one=small(["q"],rs),none=small([],rs);return run(all).known.includes("h")&&run(one).known.includes("h")&&!run(none).known.includes("h")&&!verify(one,run(all)).sound}],
["F05","Grouped AND versus alternative OR",()=>!run(jAnd).known.includes("h")&&run(jOr).known.includes("h")&&complete(jAnd,run(jAnd))&&complete(jOr,run(jOr))],
["F06","Empty premise valid rule, no self-seeding",()=>{const j=small([],[rule("fact",[],"p"),rule("use",["p"],"h")]);return eq(run(j).known,["h","p"])&&complete(j,run(j))}],
["F07","Cap retains valid partial proof but not saturation",()=>{const a=run(chain,1),b=verify(chain,a);return a.stop==="CUTOFF"&&b.sound&&!b.saturated&&!complete(chain,a)&&eq(a.known,["p","q"])&&!complete(chain,{...a,stop:"COMPLETE"})}],
["F08","Unsupported atom/rule, missing declared head, duplicate rule identity refused",()=>{const a=small(["p"],[rule("bad",["p"],"undeclared")]),b=small(["p"],[rule("same",["p"],"q"),rule("same",["q"],"h")]);return !valid(a)&&!valid(b)&&!valid(small(["unknown"],[]))}],
["F09","Wrong target, rule, premise grouping or cyclic order refused",()=>{const a=copy(c),b=copy(c),d=copy(c),e=copy(c);a.steps[0].head="z";b.steps[0].id="unknown";d.steps[0].body=[];e.steps.reverse();return [a,b,d,e].every(x=>!verify(chain,x).sound)}],
["F10","Scope and exact seed binding; invalid claimed result refused",()=>!verify({...chain,scope:"scope:other"},c).sound&&!verify({...chain,S:["p","z"]},c).sound&&!verify(chain,{...c,known:["h","p","q","z"]}).sound],
["F11","Rule order invariant closure but not chosen proof trace",()=>{const j=small(["p","q"],[rule("p",["p"],"h"),rule("q",["q"],"h")]);const a=run(j),b=run(j,4,true);return eq(a.known,b.known)&&a.steps[0].id!==b.steps[0].id&&complete(j,a)&&complete(j,b)}],
["F12","Closed superset alone does not certify leastness; complete absence not explicit negative",()=>{const j=small([],[rule("self",["p"],"p")]);const forged={scope:key,seeds:[],steps:[],known:["p"],stop:"COMPLETE"};const real=run(j);return !verify(j,forged).sound&&complete(j,real)&&!real.known.includes("p")&&!real.known.includes("-p")}]
];
const controls=cases.map(([id,name,test])=>({id,name,pass:test()}));
ok(profiles.every(x=>x.pass)&&controls.every(x=>x.pass),"fixture failure");

console.log({profiles,controls});
```

## 7. MF delta, deferrals and stop
[Active formal candidates](primary-examination/MF-formal-candidates.md) revision 6 adds MF-A-0039..0046 (46 total), all PENDING. Original 452 groups and 38 atomic records retained. Selected MF-A-0002 proof sketch developed but not promoted. All new entries have source provenance, declared assumptions, statement, argument/evidence, dependency proposals and later correspondence obligations. No duplicate theorem for MF-A-0002; MF-A-0045 scoped regime application may be consolidated later. MF-A-0046 analytic cardinality issue retained for S04; not full AFT study. Existing MRB-005/006/010 and CRB-002/003 preserve broader recursive SHACL, stratified/nonmonotone semantics, unrestricted quantification, ontology/query translations, full dependency/caller reconciliation. Required proof/coverage/grounding and current repo correspondence not waived. No new backlog package, official OI disposition or production changes.
**ACCEPTED_WITHIN_SCOPE**: S03 core and I2 complete for selected finite positive ground reference, two source reviews, 76 checked cases, bounded research profile and provisional proof/stop contract. No full RDF/SHACL conformance, no independently qualified theorem, no actual engine tests or S00 readiness. PDF screenshots failed, threshold formula visual issue unresolved; no external version collation. I3 remains open, shared later. Next R5 S04 (then S07 before maintenance/revision) only on owner continuation; no subsequent milestone started.
