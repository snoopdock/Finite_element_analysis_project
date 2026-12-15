'use strict';
// Bounded reference producer. No native dispatch.
function need(x,m){if(!x)throw Error(m)}
const authority={"production":false,"authorizes_new_execution":false,"mdp_hold":"UNCHANGED","stage1_writes":false,"oi10_authority":"HOLD"};
function embed(s,v){return v==="modern"?s:"1234|"+s.split(",")[0]+"|"+s.split(",").slice(1).join("")}
function external(s,v){return v==="modern"?s:[s.split("|")[1],...s.split("|")[2]].join(",")}
function actionRow(e,v){return v==="modern"?e:[external(e[0],v),e[1],e[2].split(",")[e[1]==="create-msg"?0:1],external(e[3],v)]}
function producer(req,snapshotDigest,bound,attempt,coordinate){
 need(req.request.operation.kind==="verify_finite_reachable_relation"&&req.request.dispatchable===false&&req.request.route_policy==="REFERENCE_ONLY","producer operation");
 need(Number.isInteger(bound)&&bound>=0&&bound<=32,"expansion bound");need(typeof attempt==="string"&&/^fixture-[a-z0-9-]+$/.test(attempt),"attempt identity");
 const v=req.request.model.version,root=req.request.operation.initial_state,states=[root],rank=new Map([[root,0]]),parent=new Map(),expanded=[],actions=[];
 for(let i=0;i<states.length;i++){const s=states[i],d=rank.get(s);if(d>=bound)continue;const es=coordinate.successors(embed(s,v),v).map(e=>actionRow(e,v));expanded.push(s);for(const e of es){actions.push(e);if(!rank.has(e[3])){rank.set(e[3],d+1);parent.set(e[3],e);states.push(e[3]);}}need(states.length<=req.request.limits.states&&actions.length<=req.request.limits.occurrences,"producer resource guard");}
 const X=new Set(expanded),frontier=states.filter(s=>!X.has(s)),out=new Set(actions.map(x=>x[0]));
 const valuations=states.map(state=>{const p=coordinate.properties(embed(state,v));return {state,truth:Object.fromEntries(Object.entries(p).map(([k,a])=>[k,a.length>0]))}});
 return {schema:"finite_relation_computation/v1-research",request_digest:req.request_digest,snapshot_digest:snapshotDigest,attempt_id:attempt,version:v,bound,root,states,expanded,actions,ranks:states.map(s=>[s,rank.get(s)]),parents:states.filter(s=>s!==root).map(s=>parent.get(s)),valuations,completion:expanded.filter(s=>!out.has(s)).map(s=>[s,"deadlock-completion",s]),claimed_status:frontier.length?"PARTIAL":"COMPLETE",authority:{...authority}};
}
module.exports={producer};
