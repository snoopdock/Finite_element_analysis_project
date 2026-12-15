'use strict';
// Independent graph-incidence reference checker. No production authorization.
function need(x,m){if(!x)throw Error(m)}
const key=JSON.stringify,authority={"production":false,"authorizes_new_execution":false,"mdp_hold":"UNCHANGED","stage1_writes":false,"oi10_authority":"HOLD"};
function rowsEqual(a,b){return key(a.map(key).sort())===key(b.map(key).sort())}
function shape(x,ks){need(x&&typeof x==="object"&&!Array.isArray(x)&&rowsEqual(Object.keys(x),ks),"record shape")}
function embed(s,v){return v==="modern"?s:"1234|"+s.split(",")[0]+"|"+s.split(",").slice(1).join("")}
function external(s,v){return v==="modern"?s:[s.split("|")[1],...s.split("|")[2]].join(",")}
function graphKey(g,v){
 const P=g.nodes.filter(x=>/^P[1-4]$/.test(x)).map(x=>x[1]).sort(),edges=g.edges.map(JSON.parse),h=[0,0,0,0],phase=edges.some(e=>e[1]==="leader")?1:0;
 for(const [s,r,t] of edges)if(r==="has"){need(/^P[1-4]$/.test(s)&&/^M[1-4]$/.test(t)&&h[+t[1]-1]===0,"graph projection");h[+t[1]-1]=+s[1];}
 return external((P.join("")||"-")+"|"+phase+"|"+h.join(""),v);
}
function graphOracle(s,v,graph){
 const g=graph.graphOf(embed(s,v));need(graphKey(g,v)===s,"source graph projection");const E=g.edges.map(JSON.parse),actions=[];
 for(const c of graph.candidates(g)){if(!c.admitted)continue;if(v==="historical"&&c.rule==="del-proc"){const victim="P"+c.binding.split(",")[1];need(E.some(e=>e[0]===victim&&e[1]==="nr"&&e[2].startsWith("V")),"historical dangling premise");continue;}need(c.rule!=="discard2","out-of-carrier rule");
 const w=graph.witness(embed(s,v),c.rule,c.binding),target=graphKey(w.target_graph,v);need(rowsEqual(w.target_graph.nodes,graph.graphOf(embed(target,v)).nodes)&&rowsEqual(w.target_graph.edges,graph.graphOf(embed(target,v)).edges),"target graph reconstruction");actions.push([s,c.rule,v==="modern"?c.binding:c.binding.split(",")[c.rule==="create-msg"?0:1],target]);}
 return {actions,truth:{hasLeader:E.some(e=>e[1]==="leader"),hasMsg:g.nodes.some(x=>/^M[1-4]$/.test(x)),twoLeaders:E.filter(e=>e[1]==="leader").length>1}};
}
function verify(req,fixture,e,expectedAttempt,expectedBound,graph,oracleCache){
 shape(e,["schema","request_digest","snapshot_digest","attempt_id","version","bound","root","states","expanded","actions","ranks","parents","valuations","completion","claimed_status","authority"]);shape(e.authority,Object.keys(authority));
 need(e.schema==="finite_relation_computation/v1-research"&&Object.entries(authority).every(([k,v])=>e.authority[k]===v),"result authority");
 need(e.request_digest===req.request_digest&&e.snapshot_digest===fixture.snapshot_digest&&e.version===req.request.model.version&&e.attempt_id===expectedAttempt&&e.bound===expectedBound,"attempt/request binding");
 need(Number.isInteger(e.bound)&&e.bound>=0&&e.bound<=32&&e.root===req.request.operation.initial_state,"bound or root");
 const v=e.version,S=new Set(e.states),X=new Set(e.expanded),out=new Map(),allRows=new Set(e.actions.map(key));
 need(S.size===e.states.length&&X.size===e.expanded.length&&S.has(e.root)&&[...X].every(s=>S.has(s))&&S.size<=req.request.limits.states&&e.actions.length<=req.request.limits.occurrences,"state inventory");
 need(allRows.size===e.actions.length,"duplicate action");
 for(const a of e.actions){need(Array.isArray(a)&&a.length===4&&S.has(a[0])&&S.has(a[3])&&X.has(a[0]),"action endpoint or source expansion");if(!out.has(a[0]))out.set(a[0],[]);out.get(a[0]).push(a);}
 const rank=new Map([[e.root,0]]),q=[e.root];for(let i=0;i<q.length;i++)for(const a of out.get(q[i])||[])if(!rank.has(a[3])){rank.set(a[3],rank.get(q[i])+1);q.push(a[3]);}
 need(q.length===S.size,"reachability");need(rowsEqual([...rank],e.ranks),"shortest ranks");need([...S].every(s=>rank.get(s)<=e.bound&&X.has(s)===(rank.get(s)<e.bound)),"expansion boundary");
 const parentTargets=new Set();for(const a of e.parents){need(allRows.has(key(a))&&a[3]!==e.root&&!parentTargets.has(a[3])&&rank.get(a[0])+1===rank.get(a[3]),"parent witness");parentTargets.add(a[3]);}need(parentTargets.size===S.size-1,"parent coverage");
 const expectedTruth=[],dead=[];let oracleBindings=0;
 for(const s of S){const k=v+"/"+s;let o=oracleCache.get(k);if(!o){o=graphOracle(s,v,graph);oracleCache.set(k,o);}expectedTruth.push({state:s,truth:o.truth});if(X.has(s)){need(rowsEqual(out.get(s)||[],o.actions),"exact successor coverage");oracleBindings+=o.actions.length;if(!o.actions.length)dead.push(s);}}
 const valuationMap=new Map();for(const x of e.valuations){shape(x,["state","truth"]);need(S.has(x.state)&&!valuationMap.has(x.state),"valuation inventory");shape(x.truth,["hasLeader","hasMsg","twoLeaders"]);need(Object.values(x.truth).every(v=>typeof v==="boolean"),"valuation type");valuationMap.set(x.state,x.truth);}
 for(const x of expectedTruth)if(valuationMap.has(x.state))need(Object.entries(x.truth).every(([p,b])=>valuationMap.get(x.state)[p]===b),"local truth");
 need(rowsEqual(e.completion,dead.map(s=>[s,"deadlock-completion",s])),"completion evidence");
 const frontier=[...S].filter(s=>!X.has(s)),closed=!frontier.length;need(e.claimed_status===(closed?"COMPLETE":"PARTIAL"),"closure disposition");
 const expectedStates=new Set(fixture.snapshot.states.map(x=>x.key)),expectedActions=new Set(fixture.snapshot.occurrences.filter(x=>x.role==="TRANSFORM").map(x=>key([x.source,x.label,x.binding,x.target])));
 need([...S].every(s=>expectedStates.has(s))&&e.actions.every(a=>expectedActions.has(key(a))),"frozen source correspondence");if(closed)need(S.size===expectedStates.size&&allRows.size===expectedActions.size,"closed source correspondence");
 const count=Object.fromEntries(["hasLeader","hasMsg","twoLeaders"].map(p=>[p,[...valuationMap.values()].filter(x=>x[p]).length]));
 function absence(p){return count[p]>0?"FALSE":closed&&valuationMap.size===S.size?"TRUE":"UNKNOWN"}
 return {status:closed?"VERIFIED_CLOSED_REFERENCE":"VERIFIED_PARTIAL_REFERENCE",states:S.size,expanded:X.size,occurrences:allRows.size,frontier,deadlocks:dead,verified_valuation_count:valuationMap.size,leader_exists:count.hasLeader>0?"TRUE":closed&&valuationMap.size===S.size?"FALSE":"UNKNOWN",two_leaders_absent:absence("twoLeaders"),oracle_bindings:oracleBindings,native_provenance:"NOT_APPLICABLE",authority:{...authority}};
}
module.exports={verify};
