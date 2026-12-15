'use strict';
// G04.7 cross-contract receipt and frozen relation consistency. No production authorization.
const pins={
  "g035-consolidated-capability-boundary.json": "f42a63c39a23ef10712a4652cf2395bce9770c7e",
  "g041-research-inventory-receipt.json": "b6f0f4d83bd32f9778bae5c2ed20f508e356066b",
  "g042-identity-correspondence-receipt.json": "119db4c5003a4785d5ffd11a741ca7e17a62a3f9",
  "g043-reconstructed-rewrite-witness-receipt.json": "5a5586fdc677016da3264d115adea64913a843fc",
  "g044-reference-closure-and-property-receipt.json": "f9916b4b82304d423c3d6229b98dabae8e8d45ae",
  "g045-temporal-reference-and-witness-receipt.json": "f1cdd5396102917b32da38c1b86be9cce81da206",
  "g046-prospective-selection-receipt.json": "a450faa3f0f08e50eb1d6e8e64d416a3b23d308e",
  "g024e-capability-boundary.json": "d8467411939e297d3ebbc0a7f68e5829686af09d",
  "g034e-capability-boundary.json": "ddacaf65383460d7367e6b289cb6f3335e4bb26a",
  "historical-strict-dangling-reference-relation.json": "502296b81330c12f25c8f73930865018dbff3468",
  "modern-reachable-states.tsv": "f4d9b4a7326cc3d37a65a855233656d8bd11fa90",
  "modern-reachable-actions.tsv": "91f74937e9d296bde24142bdc0868f638d967ad7",
  "modern-reachable-support.tsv": "c68692a4c9edaa78fb8644dd4d9c984a67f51817",
  "modern-reachable-properties.tsv": "930ff557f5e2dbb4035be7659214ddf70f14e634",
  "modern-reachable-completion.tsv": "7d362ef862ce3152d97277021307be348a9f6919"
};
function need(x,m){if(!x)throw Error(m)}
function stable(v){if(v===null||typeof v==="string"||typeof v==="boolean"||typeof v==="number"&&Number.isFinite(v))return JSON.stringify(v);if(Array.isArray(v))return "["+v.map(stable).join(",")+"]";if(v&&Object.getPrototypeOf(v)===Object.prototype)return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+stable(v[k])).join(",")+"}";throw Error("non-JSON value")}
const eq=(a,b)=>stable(a)===stable(b),key=JSON.stringify;
const authority={"production":false,"authorizes_new_execution":false,"mdp_hold":"UNCHANGED"},names=["g035-consolidated-capability-boundary.json","g041-research-inventory-receipt.json","g042-identity-correspondence-receipt.json","g043-reconstructed-rewrite-witness-receipt.json","g044-reference-closure-and-property-receipt.json","g045-temporal-reference-and-witness-receipt.json","g046-prospective-selection-receipt.json"],statuses=["PASS_SCOPED_HISTORICAL_MODERN_QUALIFICATION_WITH_EXCLUSIONS","PASS_SCOPED_RESEARCH_INVENTORY_CONTRACT","PASS_SCOPED_IDENTITY_AND_PROJECTION_CONTRACT","PASS_SCOPED_RECONSTRUCTED_REWRITE_WITNESS_CONTRACT","PASS_SCOPED_REFERENCE_CLOSURE_AND_PROPERTY_CONTRACT","PASS_SCOPED_TEMPORAL_REFERENCE_AND_WITNESS_CONTRACT","PASS_SCOPED_PROSPECTIVE_SELECTION_AND_REFERENCE_VERIFICATION"];
function rowsEqual(a,b){return eq(a.map(stable).sort(),b.map(stable).sort())}
function tally(xs){const t={};for(const x of xs)t[x]=(t[x]||0)+1;return t}
function group(xs,f){const m=new Map();for(const x of xs){const k=f(x);if(!m.has(k))m.set(k,[]);m.get(k).push(x)}return m}
function unique(xs,msg){need(new Set(xs).size===xs.length,msg);return new Set(xs)}
function inspect(d){
 const [g,i,j,k,l,m,n]=names.map(x=>JSON.parse(d[x])),h=JSON.parse(d["g024e-capability-boundary.json"]),modern=JSON.parse(d["g034e-capability-boundary.json"]);
 const safe=x=>Object.entries(authority).every(([k,v])=>x[k]===v);
 need([g,i,j,k,l,m,n].every((x,z)=>safe(x)&&x.status===statuses[z]),"stage authority or status");
 need([i.contract,j.result.authority,l.result.authority,m.result.authority,n.contract].every(safe)&&g.scopes.authorizes_new_execution===false&&i.contract.scopes.authorizes_new_execution===false&&n.contract.scopes.authorizes_new_execution===false&&modern.authorizes_new_execution===false,"nested authority");
 need(eq(i.contract.scopes,g.scopes)&&eq(n.contract.scopes,g.scopes)&&eq(h.scope,g.scopes.historical)&&eq(modern.scope,g.scopes.modern),"model scope");
 need(i.contract.anchor.blob===pins[names[0]]&&i.contract.anchor.manifest===names[0]&&i.contract.anchor.checkpoint==="1286d7a774e597353e412607ab8a23495b6c9244","inventory anchor");
 const pinMaps=[{...g.report_and_result_pins,...g.exact_input_pins},i.contract.input_pins,j.pins,k.pins,l.pins,m.pins,n.pins],allPins=new Map(Object.entries(pins));let links=0;
 for(const p of pinMaps)for(const [f,v] of Object.entries(p)){need(/^[a-f0-9]{40}$/.test(v)&&(!allPins.has(f)||allPins.get(f)===v),"cross-contract pin conflict");allPins.set(f,v);links++;}
 for(let z=2;z<names.length;z++)need(pinMaps[z][names[z-1]]===pins[names[z-1]],"predecessor pin missing");
 need(n.contract.anchor.checkpoint===n.checkpoint&&n.contract.anchor.manifest===pins[names[0]]&&n.contract.anchor.temporal_h===pins["g024e-capability-boundary.json"]&&n.contract.anchor.temporal_m===pins["g034e-capability-boundary.json"],"selection anchor");
 need(g.capabilities.length===16&&unique(g.capabilities.map(x=>x.capability),"duplicate capability").size===16&&eq(i.contract.rows.map(({prospective_work,...x})=>x),g.capabilities)&&eq(n.contract.inventory,g.capabilities),"capability inventory");
 const controls=[i.tests.negative_controls,j.controls,k.tests,l.tests.rejected,m.tests,n.tests.negative];
 need(eq(controls.map(x=>x.length),[29,10,20,14,14,25])&&controls.every(xs=>xs.every(x=>x.rejected===true&&x.expected===x.actual))&&i.tests.valid_records.length===32&&l.tests.decisions.length===5&&l.tests.decisions.every(x=>x.passed&&x.expected===x.actual),"inherited control disposition");
 const rows=f=>d[f].trimEnd().split("\n").map(x=>x.split("\t")),S=rows("modern-reachable-states.tsv"),A=rows("modern-reachable-actions.tsv"),U=rows("modern-reachable-support.tsv"),Q=rows("modern-reachable-properties.tsv"),C=rows("modern-reachable-completion.tsv"),H=JSON.parse(d["historical-strict-dangling-reference-relation.json"]);
 const state=unique(S.map(x=>x[0]),"state identity"),hs=unique(H.states.map(x=>x.key),"historical identity"),aids=unique(A.map(key),"occurrence identity"),out=group(A,x=>x[0]),stateRows=new Map(S.map(x=>[x[0],x]));
 need(A.every(x=>x.length===4&&state.has(x[0])&&state.has(x[3])),"occurrence endpoint");
 const support=group(A,x=>key([x[0],x[1],x[3]])),end=group(A,x=>key([x[0],x[3]])),dead=S.filter(x=>!out.has(x[0])).map(x=>x[0]),propNames=["hasLeader","hasMsg","twoLeaders"];
 const expectedQ=S.flatMap(x=>propNames.flatMap((p,z)=>+x[z+1]>0?[[x[0],p,x[0]]]:[]));
 need(rowsEqual(U,[...support.keys()].map(JSON.parse)),"raw support reconciliation");
 need(rowsEqual(Q,expectedQ),"raw property reconciliation");
 need(rowsEqual(C,dead.map(s=>[s,"deadlock-completion",s])),"raw completion reconciliation");
 const root="1234|0|0000",rank=new Map([[root,0]]),queue=[root];
 for(let z=0;z<queue.length;z++)for(const e of out.get(queue[z])||[])if(!rank.has(e[3])){rank.set(e[3],rank.get(queue[z])+1);queue.push(e[3]);}
 need(queue.length===state.size&&S.every(x=>rank.get(x[0])===+x[4]&&(x[0]===root?x[5]==="-":aids.has(key(x.slice(5)))&&rank.get(x[5])===+x[4]-1&&x[8]===x[0])),"raw reachability certificate");
 const hOut=group(H.arcs,x=>x.source),hdead=H.states.filter(x=>!hOut.has(x.key)).length;
 need(H.arcs.every(e=>hs.has(e.source)&&hs.has(e.target))&&H.states.every(x=>x.transformer_outdegree===(hOut.get(x.key)||[]).length),"historical incidence");
 const histKey=s=>s.split("|").slice(1).join("|").replace("|",",").split(",").flatMap((v,z)=>z?[...v]:[v]).join(","),full=A.filter(x=>x[0].startsWith("1234|")&&x[3].startsWith("1234|"));
 need(rowsEqual(full.map(([s,r,b,t])=>[histKey(s),r,+b.split(",")[r==="create-msg"?0:1],histKey(t)]),H.arcs.map(x=>[x.source,x.rule,x.message,x.target])),"historical induced correspondence");
 const proj=s=>s.split("|").slice(1).join("|"),fibers=group(S,x=>proj(x[0])),collisions=[...support].filter(([_,v])=>v.length>1).map(([z,v])=>({support:JSON.parse(z),bindings:v.map(x=>x[2])}));
 const shape=j.result;
 need(shape.carrier.modern===S.length&&shape.carrier.historical===H.states.length&&shape.carrier.projection_classes===fibers.size&&eq(shape.carrier.fibers,tally([...fibers.values()].map(v=>v.length)))&&shape.support.occurrences===A.length&&shape.support.labelled===support.size&&shape.support.unlabelled===end.size&&eq(shape.support.labelled_fibers,tally([...support.values()].map(v=>v.length)))&&eq(shape.support.collisions,collisions),"identity census");
 const projected=new Set(A.map(e=>key([proj(e[0]),e[1],proj(e[3])]))),historicalSupport=new Set(H.arcs.map(e=>key([e.source.split(",")[0]+"|"+e.source.split(",").slice(1).join(""),e.rule,e.target.split(",")[0]+"|"+e.target.split(",").slice(1).join("")]))),extra=[...projected].filter(x=>!historicalSupport.has(x)).sort().map(JSON.parse);
 need(shape.quotient.projected_modern_support===projected.size&&shape.quotient.historical_support===historicalSupport.size&&rowsEqual(shape.quotient.extra,extra)&&shape.quotient.missing.length===0&&[...historicalSupport].every(x=>projected.has(x)),"projection support census");
 const stability={};for(const labelled of [true,false])for(const total of [false,true]){const n=(labelled?"labelled":"unlabelled")+"_"+(total?"total":"raw"),bad=[];for(const [p,ss] of fibers){const signatures=ss.map(([s])=>{const es=(out.get(s)||[]).map(e=>labelled?[e[1],proj(e[3])]:[proj(e[3])]);if(total&&!out.has(s))es.push(labelled?["deadlock-completion",proj(s)]:[proj(s)]);return key([...new Set(es.map(key))].sort())});if(new Set(signatures).size>1)bad.push(p);}stability[n]=bad.sort();need(rowsEqual(bad,shape.carrier.unstable_classes[n]),"projection stability census");}
 const perRule=group(A,x=>x[1]),effects=k.result.effects;
 need(k.result.states===S.length&&k.result.occurrences===A.length&&Object.keys(effects).length===perRule.size&&[...perRule].every(([r,a])=>{const e=effects[r];return e.occurrences===a.length&&e.self===a.filter(x=>x[0]===x[3]).length&&e.process_aliases===a.filter(x=>{const b=x[2].split(",");return r==="del-proc"?new Set(b).size<3:r!=="create-msg"&&b[0]===b[2]}).length}),"rewrite occurrence census");
 need(Object.values(effects).reduce((a,x)=>a+x.recreated_edges,0)===shape.support.transformer_self_occurrences&&shape.support.transformer_self_occurrences===A.filter(x=>x[0]===x[3]).length&&shape.support.transformer_self_support===[...support.values()].filter(v=>v[0][0]===v[0][3]).length&&effects["del-proc"].occurrences===shape.quotient.deletion_projection_self_occurrences&&k.result.prior_native_counts.collapse_commuting_diagrams===A.length,"rewrite identity obligations");
 const propCensus={},propHistogram={};for(let z=0;z<3;z++){const v=S.map(x=>+x[z+1]);propCensus[propNames[z]]={local_evaluations:v.length,true_states:v.filter(x=>x>0).length,false_states:v.filter(x=>!x).length,candidates:v.reduce((a,b)=>a+b,0),multiple_candidate_states:v.filter(x=>x>1).length};propHistogram[propNames[z]]=tally(v);}
 need(eq(l.result.property_census,propCensus)&&k.result.prior_native_counts.property_representatives===Q.length&&k.result.prior_native_counts.property_representative_agreement===Q.length,"property denominator");
 need(eq(l.result.modern,{states:S.length,occurrences:A.length,deadlocks:dead.length,parents:S.length-1,max_rank:Math.max(...rank.values())})&&l.result.historical.states===H.states.length&&l.result.historical.occurrences===H.arcs.length&&l.result.historical.deadlocks===hdead,"closure census");
 need(l.result.sweep.length===17,"expansion boundaries");
 for(const v of l.result.sweep){const D=S.filter(x=>rank.get(x[0])<=v.depth),X=D.filter(x=>rank.get(x[0])<v.depth),F=D.filter(x=>rank.get(x[0])===v.depth);need(v.discovered===D.length&&v.expanded===X.length&&v.open===F.length&&v.occurrences===A.filter(e=>rank.get(e[0])<v.depth).length&&v.false_deadlocks===F.filter(x=>out.has(x[0])).length&&v.verified_deadlocks===X.filter(x=>!out.has(x[0])).length,"expansion census");need(v.two_leaders_absent.value===(F.length?"UNKNOWN":"TRUE"),"negative evidence promotion");}
 const finalOpen=l.result.last_frontier;need(rowsEqual(finalOpen,S.filter(x=>rank.get(x[0])===15).map(x=>x[0]))&&rowsEqual(l.result.missing_occurrences,A.filter(e=>finalOpen.includes(e[0]))),"last frontier occurrence identity");
 const queries=l.result.property_query_examples;need(eq(Object.fromEntries(Object.entries(queries).map(([k,v])=>[k,v.value])),{no_leader_found_at_depth4:"UNKNOWN",leader_found_at_depth5:"TRUE",no_two_leaders_with_one_evaluation_missing:"UNKNOWN",no_two_leaders_closed:"TRUE",no_leader_closed:"FALSE"}),"query evidence disposition");
 const nativeRoute=(v,x)=>v==="historical"?(x.qualification==="NATIVE_SCOPED"?(x.logic==="CTL"?"CTL_MARKER_N":"LTL_STRATEGY_T"):null):x.native?.route||null;
 const temporal=[];for(const [version,rs] of [["historical",h.records],["modern",modern.cells]])for(const x of rs){temporal.push({version,id:x.id,profile:x.profile,logic:x.logic,formula:x.formula,verdict:version==="historical"?x.verdict:x.reference.verdict,count:x.logic==="CTL"?(version==="historical"?x.satisfying_states:x.reference.count):null,native_route:nativeRoute(version,x),reference_route:"FINITE_REFERENCE",reference_set:version==="modern"&&x.logic==="CTL"?x.reference.set:null});}
 const cellId=x=>[x.version,x.id,x.profile].join("/");
 unique(temporal.map(cellId),"duplicate temporal cell");need(temporal.length===80&&rowsEqual(temporal,n.contract.rows),"temporal selection scope");
 need(rowsEqual(m.result.results,temporal.map(x=>({version:x.version,id:x.id,profile:x.profile,truth:x.verdict,count:x.count,native_inherited:!!x.native_route}))),"temporal verdict correspondence");
 need(temporal.filter(x=>x.native_route).length===28&&temporal.every(x=>!x.profile.startsWith("WF")||!x.native_route),"native qualification promotion");
 const falseLTL=temporal.filter(x=>x.logic==="LTL"&&!x.verdict);need(rowsEqual(m.result.witnesses.map(cellId),falseLTL.map(cellId))&&m.result.witnesses.every(x=>x.truth===false&&x.cycle>0&&(!x.profile.startsWith("WF")||x.justice.every(y=>y.disabled||y.taken))),"temporal witness coverage");
 const actualEdges=new Set(A.map(e=>key([...e,"A"]))),completeEdges=new Set(C.map(([s,r,t])=>key([s,r,null,t,"C_A"])));
 for(const [kind,v] of Object.entries({ordinary:m.result.partial.ordinary,fair:m.result.partial.fair})){const w=v.witness;let at=root,entry;need(w.cycle.length>0,"partial cycle empty");for(const e of w.prefix){need(at===e[0]&&actualEdges.has(key(e))&&rank.get(e[0])<v.min_expansion_boundary,"partial witness prefix");at=e[3];}entry=at;for(const e of w.cycle){need(at===e[0]&&(actualEdges.has(key(e))||completeEdges.has(key(e)))&&rank.get(e[0])<v.min_expansion_boundary,"partial witness cycle");at=e[3];}
 need(at===entry&&[...w.prefix,...w.cycle].every(e=>+stateRows.get(e[0])[1]===0),"partial counterexample truth");
 if(kind==="fair")need(w.cycle.every(e=>e[4]==="C_A"&&!out.has(e[0]))&&w.justice.every(x=>x.disabled&&!x.taken),"fair completion evidence");
 else need(w.cycle.every(e=>(out.get(e[0])||[]).some(a=>a[1]==="create-msg"&&a[2]==="1"))&&!w.cycle.some(e=>e[1]==="create-msg"&&e[2]==="1"),"fairness omission evidence");
 }
 const policies=["NATIVE_ONLY","REFERENCE_ONLY","PREFER_NATIVE_ALLOW_REFERENCE"],expectedPlans=[];
 for(const x of temporal)for(const policy of policies){const route=policy==="NATIVE_ONLY"?x.native_route:policy==="REFERENCE_ONLY"?x.reference_route:x.native_route||x.reference_route;expectedPlans.push({version:x.version,id:x.id,profile:x.profile,policy,route,disposition:route?"RESEARCH_PLAN_ONLY":"REJECTED",fallback:policy==="PREFER_NATIVE_ALLOW_REFERENCE"&&!x.native_route});}
 need(rowsEqual(expectedPlans,n.tests.plans),"temporal policy matrix");
 const supported={frozen_reachable_relation:["HISTORICAL_CLOSURE_EVIDENCE","MODERN_CLOSURE_EVIDENCE","FINITE_REFERENCE"],frozen_property_truth:["HISTORICAL_OBSERVATION_EVIDENCE","MODERN_REPRESENTATIVE_EVIDENCE","FINITE_REFERENCE"],scoped_survivor_witness:[null,"MODERN_SCOPED_WITNESS_EVIDENCE",null],scoped_selected_creator:[null,"MODERN_RECONSTRUCTED_CREATOR_EVIDENCE",null],scoped_typed_guard:["HISTORICAL_TYPED_GUARD_EVIDENCE","MODERN_OFF_GRAPH_GUARD_EVIDENCE",null]};
 const excluded=["general_property_enumeration","general_parallel_edge_morphism","full_rhs_comatch","arbitrary_grammar_rewrite","migration_roundtrip","raw_boolean_general","native_fairness","generic_cli_temporal","generic_product_identity"];
 need(eq(n.contract.operations.map(x=>x.id).sort(),[...Object.keys(supported),...excluded].sort())&&n.contract.operations.every(x=>eq([x.historical,x.modern,x.reference],supported[x.id]||[null,null,null])),"structural qualification boundary");
 const sp=[];for(const x of n.contract.operations)for(const version of ["historical","modern"])for(const policy of policies){const route=policy==="NATIVE_ONLY"?x[version]:policy==="REFERENCE_ONLY"?x.reference:x[version]||x.reference;sp.push({operation:x.id,version,policy,route,disposition:route?"RESEARCH_PLAN_ONLY":"REJECTED"});}
 need(rowsEqual(sp,n.tests.structuralPlans),"structural policy matrix");
 need(rowsEqual(n.tests.checks,temporal.filter(x=>x.logic==="CTL").map(x=>({version:x.version,id:x.id,profile:x.profile,count:x.count}))),"independent CTL check coverage");
 const a=n.tests.positive_discriminators.native_set_agreement,f=n.tests.positive_discriminators.fallback;need(safe(a)&&a.disposition==="EXACT_REFERENCE_AGREEMENT"&&a.verified_native===false&&a.native_execution_evidence==="NOT_VERIFIED"&&safe(f)&&safe(f.next)&&f.prior_disposition==="NATIVE_UNVERIFIED"&&f.disposition==="SEPARATE_REFERENCE_PLAN_ONLY"&&f.next.route==="FINITE_REFERENCE"&&f.next.request.route_policy==="REFERENCE_ONLY"&&eq(f.next.request.scope,g.scopes[f.next.request.version]),"fallback or provenance promotion");
 return {pin_links:links,unique_pin_names:allPins.size,directly_read_inputs:Object.keys(pins).length,unread_transitive_pins:[...allPins.keys()].filter(x=>!Object.hasOwn(pins,x)).sort(),stage_statuses:statuses,prior_negative_controls:controls.map(x=>x.length),state_counts:{historical:H.states.length,modern:S.length},occurrence_counts:{historical:H.arcs.length,modern:A.length},support:support.size,properties:Q.length,deadlocks:dead.length,projection_instability_counts:Object.fromEntries(Object.entries(stability).map(([k,v])=>[k,v.length])),property_histogram:propHistogram,temporal:{cells:temporal.length,native:temporal.filter(x=>x.native_route).length,reference_only:temporal.filter(x=>!x.native_route).length,negative_lasso_records:falseLTL.length},selection:{cases:expectedPlans.length+sp.length,accepted:[...expectedPlans,...sp].filter(x=>x.route).length,rejected:[...expectedPlans,...sp].filter(x=>!x.route).length},raw_partial_witnesses:2,authority};
}
function exercise(d){
 const tests=[];function reject(name,expected,mut){const z={...d};const change=(f,fn)=>{const a=JSON.parse(z[f]);fn(a);z[f]=key(a);};mut(z,change);let actual="NOT_REJECTED";try{inspect(z)}catch(e){actual=e.message;}need(actual===expected,name+" "+actual);tests.push({name,expected,actual,rejected:true});}
 reject("stage pass without authority boundary","stage authority or status",(z,c)=>c(names[3],x=>x.production=true));
 reject("nested authority escalation","nested authority",(z,c)=>c(names[6],x=>x.contract.authorizes_new_execution=true));
 reject("cross-stage binary identity substitution","model scope",(z,c)=>c(names[6],x=>x.contract.scopes.modern.binary_sha256="changed"));
 reject("wrong predecessor pin","cross-contract pin conflict",(z,c)=>c(names[4],x=>x.pins[names[3]]="0".repeat(40)));
 reject("missing predecessor pin","predecessor pin missing",(z,c)=>c(names[4],x=>delete x.pins[names[3]]));
 reject("missing capability","capability inventory",(z,c)=>c(names[6],x=>x.contract.inventory.pop()));
 reject("erase prior rejection","inherited control disposition",(z,c)=>c(names[5],x=>x.tests[0].rejected=false));
 reject("state carrier count preserved but identity duplicated","state identity",z=>{const a=z["modern-reachable-states.tsv"].trimEnd().split("\n");a[1]=a[0];z["modern-reachable-states.tsv"]=a.join("\n")});
 reject("support row substitution at equal cardinality","raw support reconciliation",z=>{const a=z["modern-reachable-support.tsv"].trimEnd().split("\n");a[1]=a[0];z["modern-reachable-support.tsv"]=a.join("\n")});
 reject("promote occurrence support to occurrence count","identity census",(z,c)=>c(names[2],x=>x.result.support.occurrences=x.result.support.labelled));
 reject("erase projected extra support","projection support census",(z,c)=>c(names[2],x=>x.result.quotient.extra.pop()));
 reject("projection instability understated","projection stability census",(z,c)=>c(names[2],x=>x.result.carrier.unstable_classes.labelled_raw.pop()));
 reject("self rewrite incorrectly treated as pure observation","rewrite identity obligations",(z,c)=>c(names[3],x=>x.result.effects.forward.recreated_edges=0));
 reject("native representatives substituted for structural candidates","property denominator",(z,c)=>c(names[4],x=>x.result.property_census.hasMsg.candidates=1050));
 reject("full state discovery promoted to complete expansion","expansion census",(z,c)=>c(names[4],x=>{x.result.sweep[15].expanded=1081;x.result.sweep[15].open=0;}));
 reject("unknown promoted to negative satisfaction","negative evidence promotion",(z,c)=>c(names[4],x=>x.result.sweep[4].two_leaders_absent.value="TRUE"));
 reject("coordinated temporal verdict mutation in G04.5 and G04.6","temporal selection scope",(z,c)=>{c(names[5],x=>x.result.results[0].truth=false);c(names[6],x=>x.contract.rows[0].verdict=false)});
 reject("wrong formula scope with unchanged verdict","temporal selection scope",(z,c)=>c(names[6],x=>x.contract.rows[0].formula="AG twoLeaders"));
 reject("native fairness promoted in selection","temporal selection scope",(z,c)=>c(names[6],x=>x.contract.rows.find(v=>v.profile.startsWith("WF")).native_route="NATIVE_FAIRNESS"));
 reject("missing temporal lasso","temporal witness coverage",(z,c)=>c(names[5],x=>x.result.witnesses.pop()));
 reject("premature fair completion","partial witness cycle",(z,c)=>c(names[5],x=>x.result.partial.fair.min_expansion_boundary=4));
 reject("wrong partial witness binding","partial witness cycle",(z,c)=>c(names[5],x=>x.result.partial.ordinary.witness.cycle[0][2]="1"));
 reject("native-only silently routed to reference","temporal policy matrix",(z,c)=>c(names[6],x=>{const p=x.tests.plans.find(p=>p.policy==="NATIVE_ONLY"&&!p.route);p.route="FINITE_REFERENCE";p.disposition="RESEARCH_PLAN_ONLY"}));
 reject("unqualified structural operation promoted","structural qualification boundary",(z,c)=>c(names[6],x=>x.contract.operations.find(o=>o.id==="general_property_enumeration").modern="MODERN_REPRESENTATIVE_EVIDENCE"));
 reject("same-size structural plan substitution","structural policy matrix",(z,c)=>c(names[6],x=>x.tests.structuralPlans[0]=x.tests.structuralPlans[1]));
 reject("reference agreement promoted to native verified","fallback or provenance promotion",(z,c)=>c(names[6],x=>x.tests.positive_discriminators.native_set_agreement.verified_native=true));
 reject("native failure history erased","fallback or provenance promotion",(z,c)=>c(names[6],x=>x.tests.positive_discriminators.fallback.prior_disposition="VERIFIED"));
 return tests;
}
if(require.main===module){const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),d={};for(const [n,p] of Object.entries(pins)){const b=fs.readFileSync(path.join(__dirname,n));if(crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')!==p)throw Error('pin '+n);d[n]=b.toString('utf8');}console.log(JSON.stringify({result:inspect(d),tests:exercise(d)},null,2));}
module.exports={inspect,exercise};
