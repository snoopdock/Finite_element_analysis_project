'use strict';
// G05.4 reference-only scoped CTL certificate.
function need(x,m){if(!x)throw Error(m)}
const authority={"production":false,"authorizes_new_execution":false,"mdp_hold":"UNCHANGED","stage1_writes":false,"oi10_authority":"HOLD"},key=JSON.stringify,copy=x=>JSON.parse(key(x));
function eqRows(a,b){return key(a.map(key).sort())===key(b.map(key).sort())}
function shape(x,ks){need(x&&typeof x==="object"&&!Array.isArray(x)&&eqRows(Object.keys(x),ks),"record shape")}
function scope(req){const r=req.request,o=r.operation;need(r.model.version==="modern"&&r.route_policy==="REFERENCE_ONLY"&&r.dispatchable===false&&o.kind==="evaluate_frozen_ctl_cell"&&o.formula_id==="CTL-03"&&o.formula==="AF hasLeader"&&key(o.ast)==='["AF","hasLeader"]'&&o.relation_profile==="T"&&o.fairness==="NONE","CTL scope")}
function prepare(req,closureReq,fixture,closureFixture,closure,attempt,bound,checker,graph,cache,u){
 scope(req);need(closureReq.request.operation.kind==="verify_finite_reachable_relation"&&u.canonical(closureReq.request.model)===u.canonical(req.request.model)&&fixture.snapshot_digest===closureFixture.snapshot_digest,"closure model binding");
 const c=u.detach(closure),check=checker(closureReq,closureFixture,c,attempt,bound,graph,cache);
 need(check.status==="VERIFIED_CLOSED_REFERENCE","insufficient closure");need(check.verified_valuation_count===check.states,"insufficient valuations");
 const S=c.states.slice(),goal=c.valuations.filter(x=>x.truth.hasLeader).map(x=>x.state);
 const edges=c.actions.map(a=>[...a,"TRANSFORM"]).concat(c.completion.map(([s,r,t])=>[s,r,null,t,"COMPLETION"]));
 const out=new Set(edges.map(e=>e[0]));need(S.every(s=>out.has(s)),"totality");
 return u.detach({request_digest:req.request_digest,snapshot_digest:fixture.snapshot_digest,closure_request_digest:closureReq.request_digest,closure_attempt:attempt,closure_digest:u.digest("G05.closure.computation.v1",c),root:c.root,states:S,goal,edges,profile:"T"});
}
function produce(input,attempt){
 const rank=new Map(input.goal.map(s=>[s,0])),out=new Map(input.states.map(s=>[s,[]]));for(const e of input.edges)out.get(e[0]).push(e);
 let round=0;while(true){const next=input.states.filter(s=>!rank.has(s)&&out.get(s).every(e=>rank.has(e[3])));if(!next.length)break;round++;for(const s of next)rank.set(s,round);}
 const excluded=input.states.filter(s=>!rank.has(s)).map(s=>[s,out.get(s).find(e=>!rank.has(e[3]))]);
 need(excluded.every(x=>x[1]),"producer complement");
 return {schema:"finite_ctl_computation/v1-research",request_digest:input.request_digest,snapshot_digest:input.snapshot_digest,closure_request_digest:input.closure_request_digest,closure_attempt:input.closure_attempt,closure_digest:input.closure_digest,attempt_id:attempt,profile:"T",formula_id:"CTL-03",formula:"AF hasLeader",truth:rank.has(input.root)?"TRUE":"FALSE",satisfying_states:[...rank.keys()].sort(),rank_certificate:[...rank].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0),excluded_successors:excluded,execution:"COMPLETE",native_provenance:"NOT_APPLICABLE",authority:{...authority}};
}
function verify(input,submission,attempt){
 shape(submission,["schema","request_digest","snapshot_digest","closure_request_digest","closure_attempt","closure_digest","attempt_id","profile","formula_id","formula","truth","satisfying_states","rank_certificate","excluded_successors","execution","native_provenance","authority"]);
 shape(submission.authority,Object.keys(authority));
 need(submission.schema==="finite_ctl_computation/v1-research"&&Object.entries(authority).every(([k,v])=>submission.authority[k]===v)&&submission.native_provenance==="NOT_APPLICABLE","result authority");
 need(["request_digest","snapshot_digest","closure_request_digest","closure_attempt","closure_digest","profile"].every(k=>submission[k]===input[k])&&submission.attempt_id===attempt,"result binding");
 need(submission.formula_id==="CTL-03"&&submission.formula==="AF hasLeader"&&submission.execution==="COMPLETE","result scope");
 const S=new Set(input.states),G=new Set(input.goal),R=new Map(),W=new Map(),sat=new Set(submission.satisfying_states),out=new Map(input.states.map(s=>[s,new Set()])),pred=new Map(input.states.map(s=>[s,new Set()])),edges=new Set(input.edges.map(key));
 for(const e of input.edges){out.get(e[0]).add(e[3]);pred.get(e[3]).add(e[0]);}
 need(sat.size===submission.satisfying_states.length&&[...sat].every(s=>S.has(s)),"set identity");
 for(const a of submission.rank_certificate){need(Array.isArray(a)&&a.length===2&&S.has(a[0])&&!R.has(a[0])&&Number.isSafeInteger(a[1])&&a[1]>=0&&a[1]<S.size,"rank inventory");R.set(...a);}
 need(eqRows([...R.keys()], [...sat]),"rank set correspondence");
 need([...G].every(s=>R.has(s)),"goal coverage");
 for(const s of G)need(R.get(s)===0,"goal rank");
 for(const [s,k] of R)if(!G.has(s)){const targets=[...out.get(s)];need(k>0&&targets.length>0&&targets.every(t=>R.has(t)&&R.get(t)<k)&&k===1+Math.max(...targets.map(t=>R.get(t))),"decreasing rank");}
 for(const a of submission.excluded_successors){need(Array.isArray(a)&&a.length===2&&S.has(a[0])&&!R.has(a[0])&&!W.has(a[0])&&!G.has(a[0]),"complement inventory");const e=a[1];need(Array.isArray(e)&&e[0]===a[0]&&edges.has(key(e))&&!R.has(e[3]),"complement successor");W.set(a[0],e);}
 need(R.size+W.size===S.size,"partition coverage");
 const reach=new Set(G),queue=[...G],remaining=new Map([...out].map(([s,t])=>[s,t.size]));
 for(let i=0;i<queue.length;i++)for(const p of pred.get(queue[i]))if(!reach.has(p)){remaining.set(p,remaining.get(p)-1);if(remaining.get(p)===0){reach.add(p);queue.push(p);}}
 need(eqRows([...reach],[...sat]),"independent fixed point");
 need(submission.truth===(sat.has(input.root)?"TRUE":"FALSE"),"initial verdict");
 let lasso=null;if(W.has(input.root)){const seen=new Map(),path=[];let s=input.root;while(!seen.has(s)){need(W.has(s),"lasso domain");seen.set(s,path.length);const e=W.get(s);path.push(e);s=e[3];}const start=seen.get(s);lasso={prefix:path.slice(0,start),cycle:path.slice(start)};need(lasso.cycle.length>0&&lasso.cycle.at(-1)[3]===lasso.cycle[0][0]&&path.every(e=>!G.has(e[0])),"lasso validity");}
 const rankHistogram={};for(const k of R.values())rankHistogram[k]=(rankHistogram[k]||0)+1;
 return {disposition:"VERIFIED_SCOPED_REFERENCE_CTL",truth:submission.truth,satisfying:sat.size,excluded:W.size,rank_histogram:rankHistogram,rank_checks:R.size,complement_checks:W.size,independent_fixed_point:true,lasso,verified_native:false,native_provenance:"NOT_APPLICABLE",authority:{...authority}};
}
function exercise(schema,coordinate,graph,closureProducer,closureChecker,raw,u,producer,checker){
 const ctx=schema.load(raw),read=n=>JSON.parse(u.fromUtf8(raw[n])),prior=read("g053-closure-vertical-slice-receipt.json"),r52=read("g052-request-evidence-fixtures-receipt.json"),spec=read("g034a-temporal-contract.json"),cert=read("g034b-reference-certificates.json"),manifest=read("g034e-capability-boundary.json");
 need(prior.status==="PASS_SCOPED_FINITE_REFERENCE_CLOSURE_VERTICAL_SLICE"&&prior.production===false,"prior boundary");
 const req=k=>schema.admit(ctx,u.canonical(schema.makeRequest(ctx,"modern",k))),cr=req("verify_finite_reachable_relation"),tr=req("evaluate_frozen_ctl_cell"),snap=schema.buildSnapshot(ctx,"modern"),cf=schema.inspectEvidence(ctx,cr,u.canonical(schema.sealEvidence(cr,snap))),tf=schema.inspectEvidence(ctx,tr,u.canonical(schema.sealEvidence(tr,snap)));
 need(r52.result.fixtures.some(x=>x.request_digest===tr.request_digest&&x.snapshot_digest===tf.snapshot_digest),"temporal request identity");
 const formula=spec.formulas.find(x=>x.id==="CTL-03");need(formula.text===tr.request.operation.formula&&u.canonical(formula.ast)===u.canonical(tr.request.operation.ast),"formula contract");
 const closure=closureProducer(cr,cf.snapshot_digest,16,"fixture-modern-16",coordinate),cache=new Map(),prep=(c=closure,a="fixture-modern-16",b=16,t=tr,f=tf)=>prepare(t,cr,f,cf,c,a,b,closureChecker,graph,cache,u),input=prep();
 need(prior.result.runs.some(x=>x.version==="modern"&&x.bound===16&&x.certificate_digest===input.closure_digest),"closure replay digest");
 const attempt="fixture-modern-ctl03-t",submission=u.parseStrict(u.canonical(producer(input,attempt))),checked=checker(input,submission,attempt);
 const cell=manifest.cells.find(x=>x.id==="CTL-03"&&x.profile==="T"),ref=cert.ctl.find(x=>x.id==="CTL-03"&&x.profile==="T"),expected=cert.sets[ref.set].flatMap(([a,b])=>cert.state_order.slice(a,b+1));
 need(ref.set===cell.reference.set&&eqRows(expected,submission.satisfying_states)&&checked.satisfying===cell.reference.count&&checked.truth===(cell.reference.verdict?"TRUE":"FALSE"),"frozen exact set");
 const tests=[];function reject(name,expected,fn){let actual="NOT_REJECTED";try{fn()}catch(e){actual=e.message}need(actual===expected,name+" "+actual);tests.push({name,expected,actual,rejected:true})}
 function mut(name,expected,fn){reject(name,expected,()=>{const s=copy(submission);fn(s);checker(input,s,attempt)})}
 reject("open closure despite full discovered carrier","insufficient closure",()=>prep(closureProducer(cr,cf.snapshot_digest,15,"fixture-modern-15",coordinate),"fixture-modern-15",15));
 reject("closed relation missing valuation","insufficient valuations",()=>{const c=copy(closure);c.valuations.pop();prep(c)});
 reject("corrupt completion before CTL","completion evidence",()=>{const c=copy(closure);c.completion.pop();prep(c)});
 reject("wrong model snapshot","closure model binding",()=>prep(closure,"fixture-modern-16",16,tr,{...tf,snapshot_digest:"wrong"}));
 reject("closure operation used as CTL","CTL scope",()=>prep(closure,"fixture-modern-16",16,cr,cf));
 mut("wrong request digest","result binding",s=>s.request_digest=cr.request_digest);
 mut("wrong closure digest","result binding",s=>s.closure_digest="0".repeat(64));
 mut("wrong closure attempt","result binding",s=>s.closure_attempt="fixture-modern-15");
 mut("wrong temporal attempt","result binding",s=>s.attempt_id="fixture-other");
 mut("wrong profile","result binding",s=>s.profile="N_TOTAL");
 mut("different formula","result scope",s=>s.formula="EF hasLeader");
 mut("partial execution","result scope",s=>s.execution="PARTIAL");
 mut("native claim","result authority",s=>s.native_provenance="VERIFIED_WITHIN_SCOPE");
 mut("duplicate satisfaction member","set identity",s=>s.satisfying_states[0]=s.satisfying_states[1]);
 mut("same-size substituted set","rank set correspondence",s=>s.satisfying_states[0]=s.excluded_successors[0][0]);
 mut("incorrect rank on goal","goal rank",s=>s.rank_certificate.find(x=>x[1]===0)[1]=1);
 mut("nonminimal positive rank","decreasing rank",s=>s.rank_certificate.find(x=>x[1]>0)[1]+=10);
 mut("missing complement record","partition coverage",s=>s.excluded_successors.pop());
 mut("invalid complement binding","complement successor",s=>s.excluded_successors.find(x=>x[1][4]==="TRANSFORM")[1][2]="invented");
 mut("completion role substitution","complement successor",s=>s.excluded_successors.find(x=>x[1][4]==="COMPLETION")[1][4]="TRANSFORM");
 mut("wrong initial verdict","initial verdict",s=>s.truth="TRUE");
 need(checked.lasso&&checked.lasso.cycle.length>0,"initial counterexample");
 const det=u.detach(submission),alter=copy(submission);alter.satisfying_states.pop();need(det.satisfying_states.length===checked.satisfying,"detachment");
 need(u.canonical(producer(input,attempt))===u.canonical(submission),"deterministic replay");
 return {request_digest:tr.request_digest,snapshot_digest:tf.snapshot_digest,closure_digest:input.closure_digest,closure_request_digest:cr.request_digest,closure_attempt:input.closure_attempt,attempt,relation:{states:input.states.length,goal_states:input.goal.length,transform_occurrences:input.edges.filter(e=>e[4]==="TRANSFORM").length,completion_occurrences:input.edges.filter(e=>e[4]==="COMPLETION").length,support:new Set(input.edges.map(e=>key([e[0],e[3]]))).size},checked,submission,certificate_digest:u.digest("G05.ctl.computation.v1",submission),negative:tests,positive:["exact frozen set","decreasing rank certificate","complement closure certificate","independent reverse worklist","initial non-goal lasso","deterministic fixture replay","detached result"],authority};
}
module.exports={prepare,produce,verify,exercise};
