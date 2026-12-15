'use strict';
// G04.6 prospective planning and reference comparison, not execution admission.
const checkpoint="0601c7892cb63ff3024f20ef50a1950d65c26bd0";
const pins={
  "g035-consolidated-capability-boundary.json": "f42a63c39a23ef10712a4652cf2395bce9770c7e",
  "g041-research-inventory-receipt.json": "b6f0f4d83bd32f9778bae5c2ed20f508e356066b",
  "g042-identity-correspondence-receipt.json": "119db4c5003a4785d5ffd11a741ca7e17a62a3f9",
  "g043-reconstructed-rewrite-witness-receipt.json": "5a5586fdc677016da3264d115adea64913a843fc",
  "g044-reference-closure-and-property-receipt.json": "f9916b4b82304d423c3d6229b98dabae8e8d45ae",
  "g045-temporal-reference-and-witness-receipt.json": "f1cdd5396102917b32da38c1b86be9cce81da206",
  "g024e-capability-boundary.json": "d8467411939e297d3ebbc0a7f68e5829686af09d",
  "g034e-capability-boundary.json": "ddacaf65383460d7367e6b289cb6f3335e4bb26a",
  "g034a-temporal-contract.json": "277b6d43dc660fb46e1abfe83c5d3b787f5fc392",
  "g034b-reference-certificates.json": "ba155ce4f592ae75b1a167a000091401002002be",
  "g024b-temporal-certificates.json": "a33635615f95fd853f50b7ea0e41409914c9783f",
  "historical-strict-dangling-reference-relation.json": "502296b81330c12f25c8f73930865018dbff3468",
  "modern-reachable-states.tsv": "f4d9b4a7326cc3d37a65a855233656d8bd11fa90",
  "modern-reachable-actions.tsv": "91f74937e9d296bde24142bdc0868f638d967ad7",
  "modern-reachable-properties.tsv": "930ff557f5e2dbb4035be7659214ddf70f14e634",
  "modern-reachable-completion.tsv": "7d362ef862ce3152d97277021307be348a9f6919",
  "GROOVE-G03.3.5-consolidated-closure-dossier.md": "cf52e5ba128ad407fa7e1416bf9085c7baf21e7e",
  "GROOVE-G02.3e-hosted-closure-result.md": "b22b79805b384444c1bb54708219c2b7a3bcc59e"
};
function need(x,m){if(!x)throw Error(m)}
function stable(v){if(v===null||typeof v==="string"||typeof v==="boolean"||typeof v==="number"&&Number.isFinite(v))return JSON.stringify(v);if(Array.isArray(v))return "["+v.map(stable).join(",")+"]";if(v&&Object.getPrototypeOf(v)===Object.prototype)return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+stable(v[k])).join(",")+"}";throw Error("non-JSON value")}
const eq=(a,b)=>stable(a)===stable(b),copy=x=>JSON.parse(JSON.stringify(x));
const authority={"production":false,"authorizes_new_execution":false,"mdp_hold":"UNCHANGED"},stages=["PASS_SCOPED_RESEARCH_INVENTORY_CONTRACT","PASS_SCOPED_IDENTITY_AND_PROJECTION_CONTRACT","PASS_SCOPED_RECONSTRUCTED_REWRITE_WITNESS_CONTRACT","PASS_SCOPED_REFERENCE_CLOSURE_AND_PROPERTY_CONTRACT","PASS_SCOPED_TEMPORAL_REFERENCE_AND_WITNESS_CONTRACT"],stageFiles=["g041-research-inventory-receipt.json","g042-identity-correspondence-receipt.json","g043-reconstructed-rewrite-witness-receipt.json","g044-reference-closure-and-property-receipt.json","g045-temporal-reference-and-witness-receipt.json"];
function build(d){
 const g=JSON.parse(d["g035-consolidated-capability-boundary.json"]),receipts=stageFiles.map(n=>JSON.parse(d[n])),h=JSON.parse(d["g024e-capability-boundary.json"]),m=JSON.parse(d["g034e-capability-boundary.json"]);
 const safe=x=>Object.entries(authority).every(([k,v])=>x[k]===v);
 need(safe(g)&&g.scopes.authorizes_new_execution===false&&receipts.every((x,i)=>safe(x)&&x.status===stages[i])&&m.authorizes_new_execution===false,"source authority");
 need(eq(receipts[0].contract.scopes,g.scopes)&&eq(h.scope,g.scopes.historical)&&eq(m.scope,g.scopes.modern),"scope reconciliation");
 need(g.capabilities.length===16&&new Set(g.capabilities.map(x=>x.capability)).size===16,"inventory coverage");
 const rows=[];
 for(const [version,records] of [["historical",h.records],["modern",m.cells]])for(const x of records){
 const native=version==="historical"?x.qualification==="NATIVE_SCOPED":!!x.native;
 const route=native?(version==="historical"?(x.logic==="CTL"?"CTL_MARKER_N":"LTL_STRATEGY_T"):x.native.route):null;
 rows.push({version,id:x.id,logic:x.logic,formula:x.formula,profile:x.profile,native_route:route,reference_route:"FINITE_REFERENCE",verdict:version==="historical"?x.verdict:x.reference.verdict,count:x.logic==="CTL"?(version==="historical"?x.satisfying_states:x.reference.count):null,reference_set:version==="modern"&&x.logic==="CTL"?x.reference.set:null});
 }
 need(rows.length===80&&new Set(rows.map(x=>[x.version,x.id,x.profile].join("/"))).size===80,"cell coverage");
 const replay=receipts[4].result.results;need(replay.length===80&&rows.every(x=>replay.some(y=>y.version===x.version&&y.id===x.id&&y.profile===x.profile&&y.truth===x.verdict&&y.count===x.count&&y.native_inherited===!!x.native_route)),"prior result reconciliation");
 need(rows.filter(x=>x.version==="historical"&&x.native_route).length===11&&rows.filter(x=>x.version==="modern"&&x.native_route).length===17&&rows.every(x=>!x.profile.startsWith("WF")||!x.native_route),"native evidence boundary");
 // Explicitly limited non-temporal plans; no generic promotion from inventory disposition.
 const operations=[
 {id:"frozen_reachable_relation",historical:"HISTORICAL_CLOSURE_EVIDENCE",modern:"MODERN_CLOSURE_EVIDENCE",reference:"FINITE_REFERENCE",obligations:["exact carrier","exact occurrence census","reachability","successor completeness","termination and frontier"]},
 {id:"frozen_property_truth",historical:"HISTORICAL_OBSERVATION_EVIDENCE",modern:"MODERN_REPRESENTATIVE_EVIDENCE",reference:"FINITE_REFERENCE",obligations:["declared atom","state identity","local truth certificate","not complete proof enumeration"]},
 {id:"scoped_survivor_witness",historical:null,modern:"MODERN_SCOPED_WITNESS_EVIDENCE",reference:null,obligations:["direct and retained target","exact surviving domain","node/edge correspondence","reconstructed isomorphism not native internal object"]},
 {id:"scoped_selected_creator",historical:null,modern:"MODERN_RECONSTRUCTED_CREATOR_EVIDENCE",reference:null,obligations:["actual unique new object","selected comatch only","fresh creator API defect retained"]},
 {id:"scoped_typed_guard",historical:"HISTORICAL_TYPED_GUARD_EVIDENCE",modern:"MODERN_OFF_GRAPH_GUARD_EVIDENCE",reference:null,obligations:["typed image","algebra","stored membership distinguished"]},
 ...["general_property_enumeration","general_parallel_edge_morphism","full_rhs_comatch","arbitrary_grammar_rewrite","migration_roundtrip","raw_boolean_general","native_fairness","generic_cli_temporal","generic_product_identity"].map(id=>({id,historical:null,modern:null,reference:null,obligations:["unqualified; obtain operation-specific evidence"]}))
 ];
 return {schema:"G04.6-prospective-selection-v1",anchor:{checkpoint,manifest:pins["g035-consolidated-capability-boundary.json"],temporal_h:pins["g024e-capability-boundary.json"],temporal_m:pins["g034e-capability-boundary.json"]},scopes:g.scopes,inventory:g.capabilities,rows,operations,...authority};
}
function select(c,q){
 const no=reason=>({disposition:"REJECTED",reason,route:null,...authority});
 try{
 if(!Object.entries(authority).every(([k,v])=>c[k]===v)||c.scopes.authorizes_new_execution!==false)return no("CONTRACT_BOUNDARY");
 if(!q||!eq(Object.keys(q).sort(),["purpose","anchor","version","scope","operation","formula_id","formula","logic","profile","route_policy"].sort()))return no("REQUEST_SHAPE");
 if(q.purpose!=="PROSPECTIVE_RESEARCH_PLAN")return no("PURPOSE_OUTSIDE_GATE");
 if(!eq(q.anchor,c.anchor))return no("ANCHOR_MISMATCH");
 if(!["historical","modern"].includes(q.version))return no("UNKNOWN_MODEL");
 if(!eq(q.scope,c.scopes[q.version]))return no("SCOPE_MISMATCH");
 if(!["NATIVE_ONLY","REFERENCE_ONLY","PREFER_NATIVE_ALLOW_REFERENCE"].includes(q.route_policy))return no("ROUTE_POLICY");
 let native,reference,obligations,cell=null;
 if(q.operation==="temporal"){
 cell=c.rows.find(x=>x.version===q.version&&x.id===q.formula_id&&x.formula===q.formula&&x.logic===q.logic&&x.profile===q.profile);
 if(!cell)return no("EXACT_CELL_NOT_QUALIFIED");
 native=cell.native_route;reference=cell.reference_route;
 obligations=cell.logic==="CTL"?["exact formula/profile","closed relation","complete satisfaction set","independent verification"]:["exact formula/profile","verified counterexample or complete product/fragment certificate","fairness local evidence when applicable","independent verification"];
 }else{
 if([q.formula_id,q.formula,q.logic,q.profile].some(v=>v!==null))return no("OPERATION_FIELD_MISMATCH");
 const x=c.operations.find(v=>v.id===q.operation);if(!x)return no("UNKNOWN_OPERATION");native=x[q.version];reference=x.reference;obligations=x.obligations;
 }
 const route=q.route_policy==="REFERENCE_ONLY"?reference:q.route_policy==="NATIVE_ONLY"?native:native||reference;
 if(!route)return no("NO_QUALIFIED_ROUTE");
 return {disposition:"RESEARCH_PLAN_ONLY",route,route_kind:route===reference?"REFERENCE":"NATIVE_EVIDENCE",fallback:q.route_policy==="PREFER_NATIVE_ALLOW_REFERENCE"&&!native&&!!reference,obligations,request:copy(q),cell:cell?copy(cell):null,...authority};
 }catch{return no("MALFORMED_REQUEST");}
}
function request(c,x,policy){return {purpose:"PROSPECTIVE_RESEARCH_PLAN",anchor:copy(c.anchor),version:x.version,scope:copy(c.scopes[x.version]),operation:"temporal",formula_id:x.id,formula:x.formula,logic:x.logic,profile:x.profile,route_policy:policy}}
function structural(c,version,operation,policy){return {purpose:"PROSPECTIVE_RESEARCH_PLAN",anchor:copy(c.anchor),version,scope:copy(c.scopes[version]),operation,formula_id:null,formula:null,logic:null,profile:null,route_policy:policy}}
function model(d,version,profile){
 const rows=n=>d[n].trimEnd().split("\n").map(x=>x.split("\t"));let S,A,Q,root,V=new Map();
 if(version==="historical"){const h=JSON.parse(d["historical-strict-dangling-reference-relation.json"]);S=h.states.map(x=>x.key);A=h.arcs.map(x=>[x.source,x.target]);Q=h.states.flatMap(x=>Object.values(x.properties).some(Boolean)?[[x.key,x.key]]:[]);root="0,0,0,0,0";for(const x of h.states)V.set(x.key,{...x.properties});}
 else{const s=rows("modern-reachable-states.tsv");S=s.map(x=>x[0]);A=rows("modern-reachable-actions.tsv").map(x=>[x[0],x[3]]);Q=rows("modern-reachable-properties.tsv").map(x=>[x[0],x[2]]);root="1234|0|0000";for(const x of s)V.set(x[0],{hasLeader:+x[1]>0,hasMsg:+x[2]>0,twoLeaders:+x[3]>0});}
 const a=new Set(A.map(e=>e[0])),n=new Set([...A,...Q].map(e=>e[0]));for(const s of S)Object.assign(V.get(s),{transformerDeadlock:!a.has(s),nativeDeadlock:!n.has(s)});
 const E=profile==="T"?[...A,...S.filter(s=>!a.has(s)).map(s=>[s,s])]:profile==="N_TOTAL"?[...A,...Q,...S.filter(s=>!n.has(s)).map(s=>[s,s])]:profile==="N"||profile==="N_RAW"?[...A,...Q]:A;
 const out=new Map(S.map(s=>[s,new Set()])),pred=new Map(S.map(s=>[s,new Set()]));for(const [s,t] of E){need(out.has(s)&&pred.has(t),"endpoint");out.get(s).add(t);pred.get(t).add(s);}
 return {S,V,root,out,pred};
}
function worklistCTL(m,ast){
 const complement=X=>new Set(m.S.filter(s=>!X.has(s)));
 function rec(a){
 if(typeof a==="string"){need(m.S.every(s=>typeof m.V.get(s)[a]==="boolean"),"atom");return new Set(m.S.filter(s=>m.V.get(s)[a]));}
 const [op,x,y]=a,X=rec(x);
 if(op==="not")return complement(X);if(op==="or")return new Set([...X,...rec(y)]);
 if(op==="AG")return complement(rec(["EF",["not",x]]));if(op==="EG")return complement(rec(["AF",["not",x]]));
 if(op==="AX")return new Set(m.S.filter(s=>[...m.out.get(s)].every(t=>X.has(t))));
 if(op==="EF"||op==="AF"){
  const R=new Set(X),queue=[...X],pending=new Map(m.S.map(s=>[s,m.out.get(s).size]));
  for(let i=0;i<queue.length;i++)for(const p of m.pred.get(queue[i])){if(R.has(p))continue;pending.set(p,pending.get(p)-1);if(op==="EF"||pending.get(p)===0){R.add(p);queue.push(p);}}
  return R;
 }
 throw Error("unsupported CTL fragment");}return rec(ast);
}
function independentSets(d,c){
 const spec=JSON.parse(d["g034a-temporal-contract.json"]),mc=JSON.parse(d["g034b-reference-certificates.json"]),hc=JSON.parse(d["g024b-temporal-certificates.json"]),models=new Map(),sets={};
 for(const x of c.rows.filter(r=>r.logic==="CTL")){
 const k=x.version+"/"+x.profile;if(!models.has(k))models.set(k,model(d,x.version,x.profile));const m=models.get(k),f=spec.formulas.find(f=>f.id===x.id);
 const actual=[...worklistCTL(m,f.ast)].sort(),expected=(x.version==="historical"?hc[x.id+"/"+x.profile].satisfying:mc.sets[x.reference_set].flatMap(([a,b])=>mc.state_order.slice(a,b+1))).slice().sort();
 need(eq(actual,expected)&&actual.length===x.count&&actual.includes(m.root)===x.verdict,"independent CTL mismatch");
 sets[x.version+"/"+x.id+"/"+x.profile]=actual;
 }return sets;
}
function compareCTL(c,sets,plan,submission){
 const no=reason=>({disposition:"INVALID_OR_UNVERIFIED",reason,verified_native:false,...authority});
 try{
 if(!plan||plan.disposition!=="RESEARCH_PLAN_ONLY"||!eq(plan,select(c,plan.request))||!plan.cell||plan.cell.logic!=="CTL")return no("PLAN_OR_OPERATION");
 if(!submission||!eq(Object.keys(submission).sort(),["request","route","verdict","satisfying_states","execution_status"].sort()))return no("RESULT_SHAPE");
 if(!eq(submission.request,plan.request)||submission.route!==plan.route)return no("RESULT_SCOPE_OR_ROUTE");
 if(submission.execution_status!=="COMPLETE")return no("INCOMPLETE_EXECUTION");
 const x=plan.cell,k=x.version+"/"+x.id+"/"+x.profile,expected=sets[k],s=submission.satisfying_states;
 if(!Array.isArray(s)||!s.every(v=>typeof v==="string")||new Set(s).size!==s.length)return no("SET_IDENTITY");
 if(!eq(s.slice().sort(),expected)||submission.verdict!==x.verdict)return no("SEMANTIC_DISAGREEMENT");
 return {disposition:"EXACT_REFERENCE_AGREEMENT",verified_native:false,certificate:"INDEPENDENT_REFERENCE_WORKLIST_SET",native_execution_evidence:plan.route_kind==="NATIVE_EVIDENCE"?"NOT_VERIFIED":"NOT_APPLICABLE",...authority};
 }catch{return no("MALFORMED_RESULT");}
}
function fallback(c,plan,reason){
 // A failed native attempt is never converted into native success. A route change is a separate plan.
 const no=r=>({disposition:"REJECTED",reason:r,...authority});
 if(!plan||plan.disposition!=="RESEARCH_PLAN_ONLY"||!eq(plan,select(c,plan.request))||plan.route_kind!=="NATIVE_EVIDENCE")return no("PLAN_NOT_NATIVE");
 if(plan.request.route_policy!=="PREFER_NATIVE_ALLOW_REFERENCE")return no("FALLBACK_NOT_AUTHORIZED_BY_REQUEST");
 if(!["ROUTE_UNAVAILABLE","RESOURCE_LIMIT","UNSUPPORTED_RUNTIME"].includes(reason))return no("PRESERVE_DISAGREEMENT_OR_INVALID_EVIDENCE");
 const next=select(c,{...plan.request,route_policy:"REFERENCE_ONLY"});if(next.disposition!=="RESEARCH_PLAN_ONLY")return no("NO_EQUIVALENT_REFERENCE_ROUTE");
 return {disposition:"SEPARATE_REFERENCE_PLAN_ONLY",prior_disposition:"NATIVE_UNVERIFIED",prior_reason:reason,next,...authority};
}
function exercise(d,c,sets){
 const plans=[],structuralPlans=[],checks=[],neg=[];
 for(const x of c.rows)for(const policy of ["NATIVE_ONLY","REFERENCE_ONLY","PREFER_NATIVE_ALLOW_REFERENCE"]){
 const p=select(c,request(c,x,policy)),expected=policy==="NATIVE_ONLY"?x.native_route:policy==="REFERENCE_ONLY"?x.reference_route:x.native_route||x.reference_route;
 need(p.route===expected&&p.disposition===(expected?"RESEARCH_PLAN_ONLY":"REJECTED")&&p.authorizes_new_execution===false,"route matrix");
 plans.push({version:x.version,id:x.id,profile:x.profile,policy,route:p.route,disposition:p.disposition,fallback:p.fallback===true});
 }
 for(const x of c.operations)for(const v of ["historical","modern"])for(const policy of ["NATIVE_ONLY","REFERENCE_ONLY","PREFER_NATIVE_ALLOW_REFERENCE"]){const p=select(c,structural(c,v,x.id,policy)),expected=policy==="NATIVE_ONLY"?x[v]:policy==="REFERENCE_ONLY"?x.reference:x[v]||x.reference;need(p.route===expected,"structural matrix");structuralPlans.push({operation:x.id,version:v,policy,route:p.route,disposition:p.disposition});}
 for(const x of c.rows.filter(x=>x.logic==="CTL")){
 const q=request(c,x,"REFERENCE_ONLY"),p=select(c,q),s={request:q,route:p.route,verdict:x.verdict,satisfying_states:sets[x.version+"/"+x.id+"/"+x.profile],execution_status:"COMPLETE"};
 const a=compareCTL(c,sets,p,s);need(a.disposition==="EXACT_REFERENCE_AGREEMENT"&&!a.verified_native,"reference comparison");checks.push({version:x.version,id:x.id,profile:x.profile,count:s.satisfying_states.length});
 }
 const x=c.rows.find(x=>x.version==="modern"&&x.id==="CTL-03"&&x.profile==="T"),q=request(c,x,"PREFER_NATIVE_ALLOW_REFERENCE"),p=select(c,q),s={request:q,route:p.route,verdict:x.verdict,satisfying_states:sets[x.version+"/"+x.id+"/"+x.profile],execution_status:"COMPLETE"};
 function control(name,expected,fn){const a=fn();need(a.reason===expected&&a.authorizes_new_execution===false,name+" "+a.reason);neg.push({name,expected,actual:a.reason,rejected:true});}
 for(const [name,reason,mut] of [
 ["execution promotion","PURPOSE_OUTSIDE_GATE",q=>q.purpose="EXECUTE_NATIVE"],["production promotion","PURPOSE_OUTSIDE_GATE",q=>q.purpose="PRODUCTION"],["wrong model scope","SCOPE_MISMATCH",q=>q.scope=copy(c.scopes.historical)],["binary substitution","SCOPE_MISMATCH",q=>q.scope.binary_sha256="wrong"],["changed grammar","SCOPE_MISMATCH",q=>q.scope.grammar_sha256="wrong"],["wrong formula text","EXACT_CELL_NOT_QUALIFIED",q=>q.formula="AF !hasLeader"],["wrong profile","EXACT_CELL_NOT_QUALIFIED",q=>q.profile="latest"],["different logic","EXACT_CELL_NOT_QUALIFIED",q=>q.logic="LTL"],["unknown policy","ROUTE_POLICY",q=>q.route_policy="FASTEST"],["extra authority flag","REQUEST_SHAPE",q=>q.production=true],["wrong checkpoint","ANCHOR_MISMATCH",q=>q.anchor.checkpoint="other"]
 ])control(name,reason,()=>{const z=copy(q);mut(z);return select(c,z)});
 for(const [name,reason,mut] of [
 ["wrong verdict","SEMANTIC_DISAGREEMENT",s=>s.verdict=!s.verdict],["same cardinality wrong set","SEMANTIC_DISAGREEMENT",s=>{const m=model(d,x.version,x.profile);s.satisfying_states[0]=m.S.find(v=>!s.satisfying_states.includes(v))}],["duplicate state","SET_IDENTITY",s=>s.satisfying_states[0]=s.satisfying_states[1]],["wrong route","RESULT_SCOPE_OR_ROUTE",s=>s.route="FINITE_REFERENCE"],["wrong request scope","RESULT_SCOPE_OR_ROUTE",s=>s.request.profile="N_TOTAL"],["incomplete output","INCOMPLETE_EXECUTION",s=>s.execution_status="TIMEOUT"],["asserted native certification","RESULT_SHAPE",s=>s.verified_native=true]
 ])control(name,reason,()=>{const z=copy(s);mut(z);return compareCTL(c,sets,p,z)});
 control("native fairness requested","NO_QUALIFIED_ROUTE",()=>select(c,request(c,c.rows.find(x=>x.profile.startsWith("WF")),"NATIVE_ONLY")));
 control("unqualified general proof enumeration","NO_QUALIFIED_ROUTE",()=>select(c,structural(c,"modern","general_property_enumeration","PREFER_NATIVE_ALLOW_REFERENCE")));
 control("historical direct survivor promotion","NO_QUALIFIED_ROUTE",()=>select(c,structural(c,"historical","scoped_survivor_witness","NATIVE_ONLY")));
 control("disagreement cannot be hidden","PRESERVE_DISAGREEMENT_OR_INVALID_EVIDENCE",()=>fallback(c,p,"SEMANTIC_DISAGREEMENT"));
 control("invalid evidence cannot be hidden","PRESERVE_DISAGREEMENT_OR_INVALID_EVIDENCE",()=>fallback(c,p,"INVALID_CERTIFICATE"));
 control("native-only cannot fallback","FALLBACK_NOT_AUTHORIZED_BY_REQUEST",()=>fallback(c,select(c,request(c,x,"NATIVE_ONLY")),"RESOURCE_LIMIT"));
 control("contract authority escalation","CONTRACT_BOUNDARY",()=>select({...c,production:true},q));
 const good=fallback(c,p,"RESOURCE_LIMIT");need(good.disposition==="SEPARATE_REFERENCE_PLAN_ONLY"&&good.next.route==="FINITE_REFERENCE"&&good.prior_disposition==="NATIVE_UNVERIFIED"&&eq(good.next.request.scope,q.scope)&&good.next.request.profile===q.profile,"fallback scope");
 const agreement=compareCTL(c,sets,p,s);need(agreement.disposition==="EXACT_REFERENCE_AGREEMENT"&&!agreement.verified_native&&agreement.native_execution_evidence==="NOT_VERIFIED","native claim boundary");
 // Cross-version analogue deliberately shares formula text; not same model.
 const h=c.rows.find(x=>x.version==="historical"&&x.id==="CTL-02"&&x.profile==="N"),modern=c.rows.find(x=>x.version==="modern"&&x.id==="CTL-02"&&x.profile==="T");need(h.verdict===true&&modern.verdict===false,"cross-model discriminator");
 return {plans,structuralPlans,checks,negative:neg,positive_discriminators:{fallback:good,native_set_agreement:agreement,cross_model:[h,modern]}};
}
if(require.main===module){const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),d={};for(const [n,p] of Object.entries(pins)){const b=fs.readFileSync(path.join(__dirname,n));if(crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')!==p)throw Error('pin '+n);d[n]=b.toString('utf8');}const contract=build(d),sets=independentSets(d,contract);console.log(JSON.stringify({contract,tests:exercise(d,contract,sets)},null,2));}
module.exports={build,select,independentSets,compareCTL,fallback,exercise};
