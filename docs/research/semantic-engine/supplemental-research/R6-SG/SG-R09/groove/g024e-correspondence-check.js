/* G02.4e research-only correspondence checker. Node.js standard library.
 * Executed reconciliation and mutation suite in V8; CLI wrapper is for reproducibility.
 */
"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
const pins={
  "g024a-temporal-contract.json": "7f8df272b92968d193741980376c969277aab207",
  "g024b-temporal-summary.json": "7204faf46624af6c0723572d2bfab79eb4ed43c8",
  "g024b-temporal-certificates.json": "a33635615f95fd853f50b7ea0e41409914c9783f",
  "g024b-temporal-witnesses.json": "399ccdad3ea773829b3a7585b1447846cdc091e6",
  "historical-strict-dangling-reference-relation.json": "502296b81330c12f25c8f73930865018dbff3468",
  "GROOVE-G02.4c-hosted-receipt.json": "30f56919bcd395e25c3775e37aa8445c66fef906",
  "GROOVE-G02.4d-hosted-receipt.json": "7b072829e1ca75e527774ec8b96a41026e8fdd79",
  "g024d-c01-success-review.json": "ba088541164bc17deaaa1464e39b80f1b4286308",
  "g024d-hosted-cli-ctl-control.log": "fc05220b685be41605d5d601e79149f2a31aed65",
  "g024d-hosted-cli-ltl-temporal.log": "9a712ab09570ea800a1a8c681b259969ec3fee8a",
  "g024d-hosted-cli-ltl-constant.log": "3939c967f832494d9023b31fe08526804d537300"
};
function reconcile(x){
 const fail=(c,m)=>{if(!c)throw Error(m)};let checks=0;const ck=(c,m)=>{fail(c,m);checks++};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);const sorted=a=>[...a].sort();const same=(a,b)=>eq(sorted(a),sorted(b));const uniq=a=>new Set(a).size===a.length;
 const C=x["g024a-temporal-contract.json"], R=x["g024b-temporal-summary.json"].evaluations, cert=x["g024b-temporal-certificates.json"], W=x["g024b-temporal-witnesses.json"], G=x["historical-strict-dangling-reference-relation.json"], CR=x["GROOVE-G02.4c-hosted-receipt.json"], LR=x["GROOVE-G02.4d-hosted-receipt.json"], review=x["g024d-c01-success-review.json"];
 const V=G.states.map(s=>s.key), by=new Map(G.states.map(s=>[s.key,s])), init=C.baseline.initial, dead=C.baseline.transformer_deadlock;
 ck(V.length===240&&uniq(V)&&by.has(init)&&by.has(dead),"carrier");
 const H=new Set(V.filter(s=>by.get(s).properties.hasLeader)), M=new Set(V.filter(s=>by.get(s).properties.hasMsg)), U=new Set(V.filter(s=>by.get(s).properties.twoLeaders));
 ck(H.size===120&&M.size===238&&U.size===0,"atoms");
 for(const s of G.states){const [p,...o]=s.key.split(",").map(Number);ck(p===s.phase&&eq(o,s.owners)&&s.properties.hasLeader===(p===1)&&s.properties.hasMsg===o.some(Boolean)&&!s.properties.twoLeaders,"carrier attributes")}
 const edgeKey=e=>JSON.stringify([e.source,e.rule,e.message??null,e.target]);const A=G.arcs.map(e=>({...e,role:"transformer"}));ck(A.length===806&&uniq(A.map(edgeKey))&&A.every(e=>by.has(e.source)&&by.has(e.target)),"transformer relation");
 const D=V.filter(s=>!A.some(e=>e.source===s));ck(eq(D,[dead]),"unique transformer deadlock");
 ck(A.every(e=>!H.has(e.source)||H.has(e.target)),"leader irreversibility");
 const props=[];for(const s of V)for(const p of ["hasLeader","hasMsg","twoLeaders"])if(by.get(s).properties[p])props.push({source:s,target:s,rule:p,message:null,role:"property"});
 const N=[...A,...props],T=[...A,{source:dead,target:dead,rule:"@completion",message:null,role:"completion"}];
 ck(N.length===1164&&T.length===807&&props.length===358,"N/T counts");
 const expectedActions=C.fair_actions;
 ck(eq(expectedActions.map(a=>[a.rule,a.message,a.phase,a.owner]),[["create-msg",1,0,0],["forward",1,0,1],["forward",1,0,2],["forward",1,0,3],["leader",1,0,4]]),"fair actions");
 const actionMatch=(e,a)=>e.role==="transformer"&&e.rule===a.rule&&e.message===a.message&&by.get(e.source).phase===a.phase&&by.get(e.source).owners[0]===a.owner;
 const enabled=(s,a)=>A.some(e=>e.source===s&&actionMatch(e,a));
 const cells=[],fairness={},witnesses=[];
 const union=(a,b)=>new Set([...a,...b]), inter=(a,b)=>new Set([...a].filter(s=>b.has(s))), complement=a=>new Set(V.filter(s=>!a.has(s)));
 for(const [profile,E] of Object.entries({N,T})){
  const out=new Map(V.map(s=>[s,E.filter(e=>e.source===s)]));ck(V.every(s=>out.get(s).length),"total "+profile);
  const reach=(start,allowed)=>{const seen=new Set([start]),q=[start];for(let i=0;i<q.length;i++)for(const e of out.get(q[i]))if(allowed.has(e.target)&&!seen.has(e.target)){seen.add(e.target);q.push(e.target)}return seen};
  ck(reach(init,new Set(V)).size===V.length,"reach "+profile);
  const pre=(a,all)=>new Set(V.filter(s=>all?out.get(s).every(e=>a.has(e.target)):out.get(s).some(e=>a.has(e.target))));
  const fp=(seed,step)=>{let a=seed;for(let i=0;i<=V.length;i++){const b=step(a);if(same(a,b))return a;a=b}throw Error("fixed point did not converge")};
  const EF=a=>fp(a,b=>union(a,pre(b,false))),AF=a=>fp(a,b=>union(a,pre(b,true))),AG=a=>complement(EF(complement(a))),EG=a=>complement(AF(complement(a)));
  const vals=[AG(complement(U)),AG(EF(H)),AF(H),EG(complement(H)),AG(union(complement(H),AG(H))),AG(union(union(complement(H),M),pre(M,true))),EF(new Set(D)),AG(new Set(V.filter(s=>N.some(e=>e.source===s))))];
  const components=allowed=>{const left=new Set(allowed),cs=[];while(left.size){const a=left.values().next().value,ra=reach(a,allowed);const c=[...ra].filter(b=>reach(b,allowed).has(a));c.forEach(s=>left.delete(s));cs.push(c)}return cs};
  const cyclic=c=>c.length>1||out.get(c[0]).some(e=>e.target===c[0]);
  const noH=new Set(V.filter(s=>!H.has(s))), cs=components(noH).filter(cyclic);
  const eligible=cs.map(c=>({states:sorted(c),justice:expectedActions.map(a=>({action:a,met:c.some(s=>!enabled(s,a))||E.some(e=>c.includes(e.source)&&c.includes(e.target)&&actionMatch(e,a))}))}));
  ck(cs.length===5&&cs.every(c=>c.length===24),"pre-election SCCs "+profile);
  ck(eligible.every(c=>c.justice.filter(j=>!j.met).length===1),"fair obstruction "+profile);
  const blocked=eligible.map(c=>({owner:by.get(c.states[0]).owners[0],size:c.states.length,unmet:c.justice.find(j=>!j.met).action})).sort((a,b)=>a.owner-b.owner);
  ck(eq(blocked.map(b=>b.owner),[0,1,2,3,4])&&blocked.every(b=>b.unmet.owner===b.owner),"individual fairness obstruction");
  for(const id of ["LTL-02","LTL-03"]){const k=id+"/WF1_"+profile, fc=cert[k].components.filter(c=>c.cyclic);ck(fc.length===eligible.length,"fair SCC certificate count");for(const c of eligible){const old=fc.find(d=>same(c.states,d.states));ck(!!old&&!old.eligible&&eq(c.justice.map(j=>j.met),old.justice.map(j=>j.met)),"fair SCC certificate justice")}}
  const edgeSet=new Set(E.map(edgeKey));
  function replay(w,kind){ck(w&&Array.isArray(w.prefix)&&Array.isArray(w.cycle)&&w.cycle.length>0,"witness "+kind);const seq=[...w.prefix,...w.cycle];ck(seq[0].source===init&&seq.every(e=>edgeSet.has(edgeKey(e)))&&seq.every((e,i)=>!i||seq[i-1].target===e.source)&&w.cycle[0].source===w.cycle.at(-1).target,"semantic lasso "+kind);return seq}
  const fw=W["fair-nonvacuity/"+profile], seq=replay(fw,"fair nonvacuity");ck(seq.some(e=>H.has(e.target))&&expectedActions.every(a=>fw.cycle.some(e=>!enabled(e.source,a))||fw.cycle.some(e=>actionMatch(e,a))),"fair nonvacuity");
  const mw=W["message2-cycle/"+profile];replay(mw,"message2");ck(mw.cycle.every(e=>!H.has(e.source))&&expectedActions.some(a=>mw.cycle.every(e=>enabled(e.source,a))&&!mw.cycle.some(e=>actionMatch(e,a))),"unfair leader-free cycle");
  const rules=[...new Set(A.map(e=>e.rule))];ck(rules.every(r=>mw.cycle.some(e=>!A.some(a=>a.source===e.source&&a.rule===r))||mw.cycle.some(e=>e.role==="transformer"&&e.rule===r)),"rule-name fairness insufficiency");
  fairness[profile]={blocked_components:blocked,nonvacuity:{prefix:fw.prefix.length,cycle:fw.cycle.length},leader_free_message2_cycle:mw.cycle.length,qualification:"REFERENCE_ONLY"};
  const lt=[U.size===0,cs.length===0,cs.length===0,A.every(e=>!H.has(e.source)||H.has(e.target)),!E.some(e=>H.has(e.source)&&!M.has(e.source)&&!M.has(e.target)),D.length===0];
  const add=(id,p,value,count)=>{const k=id+"/"+p,definition=C.properties.find(q=>q.id===id);ck(definition.expected[p]===value&&R[k].verdict===value&&R[k].formula===definition.formula,"reference verdict "+k);const native=(p==="N"&&id.startsWith("CTL-")&&Number(id.slice(-2))<=6)||(p==="T"&&id.startsWith("LTL-")&&Number(id.slice(-2))<=5);cells.push({id,logic:definition.logic,formula:definition.formula,profile:p,verdict:value,...(count===undefined?{}:{satisfying_states:count}),qualification:native?"NATIVE_SCOPED":"REFERENCE_ONLY"})};
  for(let i=0;i<8;i++){const id="CTL-"+String(i+1).padStart(2,"0"),k=id+"/"+profile;ck(same(vals[i],cert[k].satisfying)&&R[k].satisfying===vals[i].size,"CTL exact set "+k);add(id,profile,vals[i].has(init),vals[i].size)}
  for(let i=0;i<6;i++)add("LTL-"+String(i+1).padStart(2,"0"),profile,lt[i]);
  for(const id of ["LTL-02","LTL-03"])add(id,"WF1_"+profile,eligible.every(c=>c.justice.some(j=>!j.met)));
  if(profile==="N"){for(let i=0;i<6;i++){const id="CTL-"+String(i+1).padStart(2,"0"),m=CR.verification.marks[id];ck(m.initial===vals[i].has(init)&&m.satisfying===vals[i].size&&same(m.semantic_keys,vals[i]),"native CTL exact set "+id)}}
  if(profile==="T"){for(const f of LR.formulas){const id="LTL-"+String(f.index).padStart(2,"0");ck(f.index===6?f.formula==="G !hasLeader"&&!f.verdict:f.formula===C.properties.find(a=>a.id===id).formula&&f.verdict===lt[f.index-1],"native LTL formula/verdict");ck(f.status==="PASS_SCOPED_LTL_FORMULA"&&f.role_counts.BINARY===806&&f.role_counts.FLAG===358,"native LTL role receipt");
    if(f.verdict){ck(f.native_product_lasso===null&&f.stats.native_open===0&&f.stats.native_product_states===f.stats.complete_product_states&&f.stats.expansion_audit.distinct_product_edges===f.stats.complete_product_edges&&f.stats.native_result_states.length===0&&f.stats.native_result_transitions.length===0,"positive LTL closure receipt")}
    else{const w=f.native_product_lasso, seq=replay(w,"native "+id);ck(seq.every((e,i)=>!i||seq[i-1].product_target===e.product_source&&seq[i-1].buchi_target===e.buchi_source)&&seq[0].product_source==="0"&&w.cycle[0].product_source===w.entry&&w.cycle.at(-1).product_target===w.entry&&w.cycle.at(-1).buchi_target===w.cycle[0].buchi_source&&w.cycle.some(e=>f.stats.accepting_locations.includes(e.buchi_source)),"native product lasso acceptance");ck(f.index===2?!seq.some(e=>H.has(e.source)):f.index===3?!w.cycle.some(e=>H.has(e.source)):seq.some(e=>H.has(e.source))&&w.cycle.some(e=>e.rule==="@completion"),"native formula violation");ck(w.classification.startsWith("reconstructed"),"witness provenance");witnesses.push({index:f.index,prefix:w.prefix.length,cycle:w.cycle.length,kind:"RECONSTRUCTED_NATIVE_PRODUCT",completion:w.cycle.some(e=>e.rule==="@completion")})}
    const s=f.stats,a=s.expansion_audit,rv=review.formulas.find(z=>z.index===f.index);ck(a.native_append_occurrences===s.native_product_edges&&a.observed_expansion_steps===s.native_steps&&rv.appends===a.native_append_occurrences&&rv.excess===a.excess_over_single_expansion&&rv.repeated_blocks===a.repeated_nonempty_expansion_blocks&&rv.log_sha256===f.log_sha256,"expansion receipt correspondence");
  }}
 }
 ck(cells.length===32&&uniq(cells.map(c=>c.id+"/"+c.profile))&&same(Object.keys(R),cells.map(c=>c.id+"/"+c.profile)),"frozen denominator");
 ck(cells.filter(c=>c.qualification==="NATIVE_SCOPED").length===11,"native denominator");
 ck(CR.status==="PASS_SCOPED_HISTORICAL_CTL"&&LR.status==="PASS_SCOPED_HISTORICAL_LTL_CAMPAIGN"&&CR.grammar_unchanged&&LR.grammar_unchanged&&CR.native_exit===0&&CR.verification_exit===0&&CR.verification.frozen_certificate_checked,"host receipts");
 ck([CR,LR].every(r=>r.binary_sha256===C.baseline.binary_sha256&&r.grammar_sha256===C.baseline.grammar_sha256),"archive pins");
 ck(CR.verification.roles.BINARY===806&&CR.verification.roles.FLAG===358&&CR.verification.mark_records===2160,"CTL census");
 for(const [a,set] of Object.entries({hasLeader:H,hasMsg:M,twoLeaders:U}))ck(same(CR.verification.marks["ATOM-"+a].semantic_keys,set)&&CR.verification.marks["ATOM-"+a].satisfying===set.size,"atomic set");
 const bad=[];const controls=CR.verification.boolean_controls;ck(Object.keys(controls).length===12,"Boolean cases");
 for(const p of [false,true])for(const q of [false,true])for(const op of ["->","<-","<->"]){const k=`${p} ${op} ${q}`,b=controls[k],correct=op==="->"?!p||q:op==="<-"?!q||p:p===q;ck(b.standard===correct&&b.safe_actual===correct&&b.actual===(op==="<->"||p||q)&&b.actual===b.source_prediction,"Boolean receipt "+k);if(b.actual!==correct)bad.push(k)}
 ck(bad.length===6,"raw operator nonconformance");
 ck(LR.formulas.length===6&&uniq(LR.formulas.map(f=>f.index)),"LTL census");
 const cli=Object.fromEntries(LR.cli.map(c=>[c.probe,c]));const ctl=x["g024d-hosted-cli-ctl-control.log"],temp=x["g024d-hosted-cli-ltl-temporal.log"],constant=x["g024d-hosted-cli-ltl-constant.log"];
 ck(cli["ctl-control"].exit===0&&/AG !twoLeaders : satisfied/.test(ctl)&&cli["ltl-temporal"].exit===1&&/path quantifier in CTL formula/.test(temp)&&cli["ltl-constant"].exit===0&&/AG !twoLeaders : satisfied/.test(constant)&&!/false\s*:\s*(satisfied|violated)/.test(constant)&&LR.cli.every(c=>!c.timeout),"CLI diagnostics");
 const totals=LR.formulas.reduce((o,f)=>{const s=f.stats,a=s.expansion_audit;return {steps:o.steps+s.native_steps,appends:o.appends+a.native_append_occurrences,excess:o.excess+a.excess_over_single_expansion,repeated:o.repeated+a.repeated_nonempty_expansion_blocks,guards:o.guards+s.guard_receipts}}, {steps:0,appends:0,excess:0,repeated:0,guards:0});ck(eq(totals,{steps:949,appends:3490,excess:292,repeated:73,guards:4560}),"expansion totals");
 return {status:"PASS_SCOPED_TEMPORAL_CORRESPONDENCE",checks,cells,fairness,native_witnesses:witnesses,totals,raw_boolean_failures:bad,counts:{frozen:32,native_scoped:11,reference_only:21,fairness_reference_only:4,extra_native_diagnostic:1},scope:{binary_sha256:C.baseline.binary_sha256,grammar_sha256:C.baseline.grammar_sha256,historical_source_commit:C.baseline.historical_source_commit,initial:init,states:V.length,profiles:{N:N.length,T:T.length},deadlock:dead,ctl_route:"CTLMarker custom live GTS Model facade",ltl_route:"LTLStrategy + CycleAcceptor on closed GTS"},cli:{ctl_control:"SINGLE_DIAGNOSTIC_PASS",ltl:"UNQUALIFIED_CONFIRMED_DEFECT"}};
}
const mutations=[
["changed CTL semantic set",z=>z["GROOVE-G02.4c-hosted-receipt.json"].verification.marks["CTL-06"].semantic_keys[0]="0,0,0,0,0"],
["wrong path-profile verdict",z=>z["g024b-temporal-summary.json"].evaluations["LTL-05/T"].verdict=false],
["positive frontier open",z=>z["GROOVE-G02.4d-hosted-receipt.json"].formulas[0].stats.native_open=1],
["broken native product cycle",z=>z["GROOVE-G02.4d-hosted-receipt.json"].formulas[1].native_product_lasso.cycle[0].product_target="bad"],
["hidden Boolean defect",z=>z["GROOVE-G02.4c-hosted-receipt.json"].verification.boolean_controls["false -> false"].actual=true],
["false CLI result claimed",z=>z["g024d-hosted-cli-ltl-constant.log"]+="false : violated\n"],
["fair action generalized",z=>z["g024a-temporal-contract.json"].fair_actions[1].message=2],
["unaccounted stored occurrence",z=>z["GROOVE-G02.4d-hosted-receipt.json"].formulas[0].stats.expansion_audit.native_append_occurrences++],
["missing frozen cell",z=>delete z["g024b-temporal-summary.json"].evaluations["CTL-08/T"]],
["missing native formula",z=>z["GROOVE-G02.4d-hosted-receipt.json"].formulas.pop()],
["wrong grammar identity",z=>z["GROOVE-G02.4d-hosted-receipt.json"].grammar_sha256="changed"],
["fair witness broken",z=>z["g024b-temporal-witnesses.json"]["fair-nonvacuity/T"].cycle[0].rule="hasLeader"]
];
function negativeControls(inputs){return mutations.map(([name,mutate])=>{const z=JSON.parse(JSON.stringify(inputs));mutate(z);try{reconcile(z)}catch(e){return {name,rejected:true,reason:String(e.message)}}throw Error("mutation survived "+name)})}
if(require.main===module){const inputs={};for(const [name,sha] of Object.entries(pins)){const raw=fs.readFileSync(path.join(__dirname,name));const actual=crypto.createHash("sha1").update("blob "+raw.length+"\0").update(raw).digest("hex");if(actual!==sha)throw Error("pin mismatch "+name);inputs[name]=name.endsWith(".json")?JSON.parse(raw.toString("utf8")):raw.toString("utf8");}const result=reconcile(inputs);result.adversarial_controls=negativeControls(inputs);result.inputs=pins;console.log(JSON.stringify(result,null,2));}
module.exports={reconcile,negativeControls,pins};
