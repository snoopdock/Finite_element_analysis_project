'use strict';
// G05.5 trusted research attempt ledger, not a production scheduler.
function need(x,m){if(!x)throw Error(m)}
const authority={"production":false,"authorizes_new_execution":false,"mdp_hold":"UNCHANGED","stage1_writes":false,"oi10_authority":"HOLD"},policy={"wire_bytes":2000000,"automatic_retries":0},copy=x=>JSON.parse(JSON.stringify(x));
function gate(prepared,u,checker){
 const input=u.detach(prepared),attempts=new Map(),events=[];
 const fields=["request_digest","snapshot_digest","closure_request_digest","closure_attempt","closure_digest","profile"];
 function start(id,route,budget){need(typeof id==="string"&&/^fixture-[a-z0-9-]+$/.test(id)&&!attempts.has(id),"unique attempt");
 need(u.canonical(budget)===u.canonical(policy),"immutable budget");
 const a={attempt_id:id,route,budget:u.detach(budget),state:route==="REFERENCE_ONLY"?"RUNNING":"TERMINAL",execution:route==="REFERENCE_ONLY"?"RUNNING":"NOT_RUN",certificate:route==="REFERENCE_ONLY"?"NOT_CHECKED":"UNSUPPORTED",truth:"UNKNOWN",verified_native:false,submission_digest:null,detail:null,automatic_retries:0,authority:{...authority}};
 attempts.set(id,a);events.push([id,"START",a.state]);return u.detach(a);}
 function finish(id,event){
 const a=attempts.get(id);need(a,"unknown attempt");need(a.state==="RUNNING","terminal attempt");
 need(event&&Object.keys(event).sort().join(",")==="status,wire"&&["COMPLETE","PARTIAL","TIMEOUT","CANCELLED","RESOURCE_LIMIT","ERROR","INVALID_OUTPUT","UNSUPPORTED"].includes(event.status)&&(event.wire===null||typeof event.wire==="string"),"transport envelope");
 let execution=event.status,certificate="NOT_CHECKED",truth="UNKNOWN",detail=null,submission_digest=null;
 if(event.wire!==null&&event.wire.length>policy.wire_bytes){execution="RESOURCE_LIMIT";detail="wire character precheck";}
 else if(event.wire!==null){const bytes=u.utf8(event.wire);if(bytes.length>policy.wire_bytes){execution="RESOURCE_LIMIT";detail="wire byte limit";}else submission_digest=u.sha256(bytes);}
 if(execution==="COMPLETE"){
  if(event.wire===null){certificate="INVALID";detail="missing output";}
  else{let s;try{s=u.parseStrict(event.wire)}catch(e){certificate="INVALID";detail=e.message}
   if(s!==undefined){
    if(!s||typeof s!=="object"||Array.isArray(s)){certificate="INVALID";detail="result shape";}
    else if(["attempt_id",...fields].some(k=>typeof s[k]!=="string")){certificate="INVALID";detail="missing identity";}
    else if(s.attempt_id!==id||fields.some(k=>s[k]!==input[k])){certificate="STALE";detail="attempt or dependency mismatch";}
    else{try{const checked=checker(input,s,id);need(checked.disposition==="VERIFIED_SCOPED_REFERENCE_CTL"&&checked.verified_native===false,"checker disposition");certificate="VALID_WITHIN_SCOPE";truth=checked.truth;detail="independent reference verification";}
     catch(e){detail=e.message;certificate=["initial verdict","independent fixed point"].includes(detail)?"DISAGREEMENT":["record shape","result authority","result scope","set identity","rank inventory","rank set correspondence","goal coverage","goal rank","decreasing rank","complement inventory","complement successor","partition coverage"].includes(detail)?"INVALID":"CHECKER_ERROR";}}
   }
  }
 }else if(execution==="PARTIAL")certificate="INSUFFICIENT";
 else if(execution==="INVALID_OUTPUT")certificate="INVALID";
 else if(execution==="UNSUPPORTED")certificate="UNSUPPORTED";
 const final={...a,state:"TERMINAL",execution,certificate,truth,detail,submission_digest};attempts.set(id,final);events.push([id,"FINISH",execution,certificate]);return u.detach(final);
 }
 return Object.freeze({start,finish,records:()=>u.detach([...attempts.values()]),events:()=>u.detach(events)});
}
function exercise(schema,coordinate,graph,closureProducer,closureChecker,ctl,raw,u){
 const ctx=schema.load(raw),read=n=>JSON.parse(u.fromUtf8(raw[n])),prior=read("g054-ctl-vertical-slice-receipt.json"),probe=read("g055-process-probe-receipt.json");
 need(prior.status==="PASS_SCOPED_CTL_REFERENCE_VERTICAL_SLICE"&&prior.production===false&&probe.source_sha256===u.sha256(raw["g055-process-probe.js"])&&probe.rows.length===7&&probe.rows.every(x=>x.reaped),"prior evidence");
 const req=k=>schema.admit(ctx,u.canonical(schema.makeRequest(ctx,"modern",k))),cr=req("verify_finite_reachable_relation"),tr=req("evaluate_frozen_ctl_cell"),snap=schema.buildSnapshot(ctx,"modern"),cf=schema.inspectEvidence(ctx,cr,u.canonical(schema.sealEvidence(cr,snap))),tf=schema.inspectEvidence(ctx,tr,u.canonical(schema.sealEvidence(tr,snap)));
 const closure=closureProducer(cr,cf.snapshot_digest,16,"fixture-modern-16",coordinate),cache=new Map(),input=ctl.prepare(tr,cr,tf,cf,closure,"fixture-modern-16",16,closureChecker,graph,cache,u);
 need(input.request_digest===prior.result.request_digest&&input.snapshot_digest===prior.result.snapshot_digest&&input.closure_digest===prior.result.closure_digest,"input chain");
 const g=gate(input,u,ctl.verify),outcomes=[],negative=[];
 function run(id,status,wire,execution,certificate,truth="UNKNOWN"){const a=g.start(id,"REFERENCE_ONLY",policy);need(a.state==="RUNNING","start");const z=g.finish(id,{status,wire});need(z.execution===execution&&z.certificate===certificate&&z.truth===truth&&z.verified_native===false&&z.automatic_retries===0,"case "+id+" "+JSON.stringify(z));outcomes.push(z);return z;}
 function reject(name,expected,fn){let actual="NOT_REJECTED";try{fn()}catch(e){actual=e.message}need(actual===expected,name+" "+actual);negative.push({name,expected,actual,rejected:true})}
 const a=ctl.produce(input,"fixture-first"),wa=u.canonical(a);
 run("fixture-first","COMPLETE",wa,"COMPLETE","VALID_WITHIN_SCOPE","FALSE");
 const b=ctl.produce(input,"fixture-second"),wb=u.canonical(b);
 const erase=x=>{const y=copy(x);delete y.attempt_id;return y};
 need(u.canonical(erase(a))===u.canonical(erase(b))&&u.digest("G05.ctl.computation.v1",a)!==u.digest("G05.ctl.computation.v1",b),"distinct attempt determinism");
 run("fixture-second","COMPLETE",wb,"COMPLETE","VALID_WITHIN_SCOPE","FALSE");
 run("fixture-stale-attempt","COMPLETE",wa,"COMPLETE","STALE");
 for(const [field,value] of [["request_digest",input.closure_request_digest],["snapshot_digest","0".repeat(64)],["closure_digest","0".repeat(64)],["closure_attempt","fixture-modern-15"],["profile","N_TOTAL"]]){const id="fixture-stale-"+field.replaceAll("_","-"),z=ctl.produce(input,id);z[field]=value;run(id,"COMPLETE",u.canonical(z),"COMPLETE","STALE");}
 const bad=ctl.produce(input,"fixture-invalid-set");bad.satisfying_states[0]=bad.excluded_successors[0][0];run("fixture-invalid-set","COMPLETE",u.canonical(bad),"COMPLETE","INVALID");
 const disagreement=ctl.produce(input,"fixture-disagreement");disagreement.truth="TRUE";run("fixture-disagreement","COMPLETE",u.canonical(disagreement),"COMPLETE","DISAGREEMENT");
 const native=ctl.produce(input,"fixture-native");native.native_provenance="VERIFIED_WITHIN_SCOPE";run("fixture-native","COMPLETE",u.canonical(native),"COMPLETE","INVALID");
 run("fixture-malformed","COMPLETE",'{"x":1,"x":2}',"COMPLETE","INVALID");
 run("fixture-empty","COMPLETE",null,"COMPLETE","INVALID");
 for(const status of ["TIMEOUT","CANCELLED","RESOURCE_LIMIT","ERROR","INVALID_OUTPUT","PARTIAL","UNSUPPORTED"]){const id="fixture-"+status.toLowerCase().replaceAll("_","-"),payload=u.canonical(ctl.produce(input,id));run(id,status,payload,status,status==="PARTIAL"?"INSUFFICIENT":status==="INVALID_OUTPUT"?"INVALID":status==="UNSUPPORTED"?"UNSUPPORTED":"NOT_CHECKED");}
 run("fixture-wire-limit","COMPLETE"," ".repeat(policy.wire_bytes+1),"RESOURCE_LIMIT","NOT_CHECKED");
 const uns=g.start("fixture-native-route","NATIVE_ONLY",policy);need(uns.state==="TERMINAL"&&uns.execution==="NOT_RUN"&&uns.certificate==="UNSUPPORTED"&&uns.truth==="UNKNOWN","unsupported admission");outcomes.push(uns);
 reject("attempt reuse","unique attempt",()=>g.start("fixture-first","REFERENCE_ONLY",policy));
 reject("budget escalation","immutable budget",()=>g.start("fixture-budget","REFERENCE_ONLY",{...policy,wire_bytes:policy.wire_bytes+1}));
 reject("late success after timeout","terminal attempt",()=>g.finish("fixture-timeout",{status:"COMPLETE",wire:u.canonical(ctl.produce(input,"fixture-timeout"))}));
 reject("late success after cancellation","terminal attempt",()=>g.finish("fixture-cancelled",{status:"COMPLETE",wire:u.canonical(ctl.produce(input,"fixture-cancelled"))}));
 reject("duplicate completion","terminal attempt",()=>g.finish("fixture-first",{status:"COMPLETE",wire:wa}));
 reject("unknown attempt","unknown attempt",()=>g.finish("fixture-unknown",{status:"COMPLETE",wire:wa}));
 const p=closureProducer(cr,cf.snapshot_digest,15,"fixture-modern-15",coordinate),verified=closureChecker(cr,cf,p,"fixture-modern-15",15,graph,cache);
 need(verified.status==="VERIFIED_PARTIAL_REFERENCE"&&verified.states===1081&&verified.occurrences===3813&&verified.two_leaders_absent==="UNKNOWN","partial closure discriminator");
 reject("partial closure cannot enter exact CTL","insufficient closure",()=>ctl.prepare(tr,cr,tf,cf,p,"fixture-modern-15",15,closureChecker,graph,cache,u));
 const final=ctl.produce(input,"fixture-after-failures");run("fixture-after-failures","COMPLETE",u.canonical(final),"COMPLETE","VALID_WITHIN_SCOPE","FALSE");need(u.canonical(erase(final))===u.canonical(erase(a)),"post-failure deterministic result");
 const records=g.records();need(records.length===outcomes.length&&records.every(x=>x.state==="TERMINAL"&&x.automatic_retries===0&&!x.verified_native&&x.authority.production===false),"ledger integrity");
 need(records.filter(x=>x.certificate==="VALID_WITHIN_SCOPE").length===3&&records.filter(x=>x.certificate!=="VALID_WITHIN_SCOPE").every(x=>x.truth==="UNKNOWN"),"failure truth isolation");
 return {outcomes,negative,events:g.events(),partial_closure:verified,determinism:{same_mathematical_payload:true,distinct_attempt_digest:true,after_failures_same:true},process_probe:{rows:probe.rows.length,source_sha256:probe.source_sha256,scope:"synthetic subprocess only"},authority};
}
module.exports={gate,exercise};
