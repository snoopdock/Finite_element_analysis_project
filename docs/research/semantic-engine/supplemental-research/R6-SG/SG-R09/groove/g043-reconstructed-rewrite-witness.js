'use strict';
// G04.3: reconstructed mathematical witnesses, not native witness export.
const pins={
  "g042-identity-correspondence-receipt.json": "119db4c5003a4785d5ffd11a741ca7e17a62a3f9",
  "modern-reachable-actions.tsv": "91f74937e9d296bde24142bdc0868f638d967ad7",
  "modern-reachable-states.tsv": "f4d9b4a7326cc3d37a65a855233656d8bd11fa90",
  "GROOVE-G03.3.1-modern-carrier-and-rule-derivation.md": "97ada62bacc776423c44863731975172bbde018f",
  "GROOVE-G03.3.4b-witness-semantics-and-property-quotient.md": "981a666d314fcea7c48ee14510ce0fb7a96137a0",
  "GROOVE-G03.3.4b-witness-semantics-result.json": "5375f2fa3120a28b7b859277cfc54c6a0686900b",
  "GROOVE-G03.2a-hosted-differential-admission-result.md": "ad01f1169b5af7a1153196a58e841a8d2fb52a68",
  "GROOVE-G03.2b-hosted-compatibility-result.md": "cd939b170ab5fc79a8d479d7caeecde8f6a7c38a",
  "verify_modern_witnesses.py": "291ea7cdb1cee316cbbd7938cad1222ee75fcd63",
  "GROOVE-G02.3e-hosted-closure-result.md": "b22b79805b384444c1bb54708219c2b7a3bcc59e"
};
function graphOf(k){
 const [p,b,o]=k.split("|"),P=p==="-"?[]:[...p].map(Number),h=[...o].map(Number),phase=Number(b),nodes=["C",...P.map(i=>"P"+i),...h.flatMap((v,i)=>v?["M"+(i+1)]:[])],edges=[];
 const add=(a,l,t)=>edges.push(JSON.stringify([a,l,t]));
 add("C","count","V4");
 for(const i of P){add("P"+i,"nr","V"+i);add("P"+i,phase&&i===P[0]?"leader":"follower","P"+i);}
 for(let i=1;i<P.length;i++)add("P"+P[i-1],"next","P"+P[i]);
 if(P.length&&!phase)add("P"+P.at(-1),"next","P"+P[0]);
 for(let i=0;i<4;i++)if(h[i]){add("M"+(i+1),"nr","V"+(i+1));add("P"+h[i],"has","M"+(i+1));}
 const values=[...new Set(edges.map(JSON.parse).map(e=>e[2]).filter(x=>x.startsWith("V")))];
 return {nodes:[...nodes,...values].sort(),edges:edges.sort()};
}
function candidates(g){
 const es=g.edges.map(JSON.parse),has=(s,l,t)=>g.edges.includes(JSON.stringify([s,l,t])),out=[];
 const push=(rule,binding,blocked,reason)=>out.push({rule,binding:binding.join(","),admitted:!blocked,reason});
 for(const p of g.nodes.filter(n=>/^P/.test(n))){let i=Number(p.slice(1));push("create-msg",[i],g.nodes.includes("M"+i),"same-number NAC");}
 for(const [u,l,v] of es.filter(e=>e[1]==="next")){
  if(has(v,"follower",v))for(const [_,__,w] of es.filter(e=>e[0]===v&&e[1]==="next")){
   const matched=new Set([[u,"next",v],[v,"next",w],[v,"follower",v]].map(JSON.stringify));
   const residual=es.filter(e=>(e[0]===v||e[2]===v)&&!e[2].startsWith("V")&&!matched.has(JSON.stringify(e)));
   push("del-proc",[u,v,w].map(x=>Number(x.slice(1))),residual.length>0,"structural dangling");
  }
  for(const [_,__,m] of es.filter(e=>e[0]===u&&e[1]==="has")){
   const a=Number(u.slice(1)),i=Number(m.slice(1)),b=Number(v.slice(1));
   if(has(v,"follower",v)){push("forward",[a,i,b],!(i<b),"less-than guard");push("leader",[a,i,b],i!==b,"equality guard");}
   push("discard",[a,i,b],!(i>b),"greater-than guard");
   if(has(v,"leader",v))push("discard2",[a,i,b],false,"leader target");
  }
 }
 return out;
}
function witness(source,rule,binding){
 const g=graphOf(source),E=new Set(g.edges),N=new Set(g.nodes),v=binding.split(",").map(Number),u="P"+v[0],m="M"+v[1],t="P"+v[2],edge=(a,l,b)=>JSON.stringify([a,l,b]);
 const cand=candidates(g).find(c=>c.rule===rule&&c.binding===binding);
 if(!cand||!cand.admitted)throw Error("inadmissible match");
 const matched=[],erased=new Set(),removed=new Set(),created=new Set(),added=new Set(),guards=[],anchor=[],creator={};
 const read=(a,l,b)=>{let e=edge(a,l,b);if(!E.has(e))throw Error("match incidence");matched.push(e);return e;};
 const del=(a,l,b)=>erased.add(read(a,l,b));
 const add=(a,l,b)=>added.add(edge(a,l,b));
 if(rule==="create-msg"){
  read(u,"nr","V"+v[0]);anchor.push(u,"V"+v[0]);const q="M"+v[0];guards.push({kind:"NAC",predicate:"same-number Msg absent",value:true});created.add(q);creator["2"]=q;add(q,"nr","V"+v[0]);add(u,"has",q);
 }else if(rule==="del-proc"){
  const victim="P"+v[1];read(u,"next",victim);read(victim,"next",t);read(victim,"follower",victim);anchor.push(u,victim,t);removed.add(victim);
  guards.push({kind:"dangling",predicate:"all incident nonvalue edges matched",value:true});
  if(!removed.has(u)&&!removed.has(t))add(u,"next",t);
 }else{
  read(u,"has",m);read(u,"next",t);read(m,"nr","V"+v[1]);read(t,"nr","V"+v[2]);
  if(rule==="forward"||rule==="leader")read(t,"follower",t);
  guards.push({kind:"algebra",sort:"bool",operands:[v[1],v[2]],operator:rule==="forward"?"<":rule==="discard"?">":"=",value:true,stored:false});
  if(rule==="forward"){del(u,"has",m);add(t,"has",m);anchor.push(u,m,t);}
  else if(rule==="discard"){removed.add(m);anchor.push(m);}
  else if(rule==="leader"){removed.add(m);del(u,"next",t);del(t,"follower",t);add(t,"leader",t);anchor.push(u,m,t);}
  else throw Error("unhandled rule");
 }
 for(const e of E){const [a,l,b]=JSON.parse(e);if(removed.has(a)||removed.has(b))erased.add(e);}
 const nextEdges=new Set([...E].filter(e=>!erased.has(e)));
 // Simple edge creation coalesces with a surviving edge, not with an erased edge.
 const actualCreatedEdges=new Set([...added].filter(e=>!nextEdges.has(e)));
 for(const e of added)nextEdges.add(e);
 const nextNodes=new Set([...N].filter(x=>!removed.has(x)).concat([...created]));
 for(const n of nextNodes)if(n.startsWith("V")&&![...nextEdges].some(e=>JSON.parse(e)[2]===n)){nextNodes.delete(n);removed.add(n);}
 const graph={nodes:[...nextNodes].sort(),edges:[...nextEdges].sort()};
 const surviveN=[...N].filter(x=>!removed.has(x)).sort(),surviveE=[...E].filter(e=>!erased.has(e)).sort();
 const retainedAnchor=anchor.filter(x=>surviveN.includes(x));
 return {source,rule,binding,matched_edges:matched,anchor_nodes:anchor,conditions:guards,removed_nodes:[...removed].sort(),erased_edges:[...erased].sort(),created_nodes:[...created].sort(),created_edges:[...actualCreatedEdges].sort(),survivor_nodes:surviveN,survivor_edges:surviveE,selected_anchor_images:retainedAnchor,creator_comatch:creator,target_graph:graph,edge_recreated:[...actualCreatedEdges].filter(e=>erased.has(e)).sort()};
}
function calculate(d){
 const need=(x,m)=>{if(!x)throw Error(m)},key=JSON.stringify,rows=n=>d[n].trimEnd().split("\n").map(x=>x.split("\t")),count=(o,k)=>o[k]=(o[k]||0)+1;
 const prior=JSON.parse(d["g042-identity-correspondence-receipt.json"]);need(prior.status==="PASS_SCOPED_IDENTITY_AND_PROJECTION_CONTRACT"&&prior.authorizes_new_execution===false&&prior.production===false&&prior.mdp_hold==="UNCHANGED","authority boundary");
 const ss=rows("modern-reachable-states.tsv"),aa=rows("modern-reachable-actions.tsv"),S=new Set(ss.map(x=>x[0]));need(S.size===ss.length&&S.size===1081&&aa.length===3816,"carrier census");
 const actual=new Set(aa.map(x=>key(x.slice(0,3))));need(actual.size===aa.length,"occurrence identity");
 const computed=new Set(),candidateCounts={},blocked={},effects={},examples={},nodes={removed:0,created:0,surviving:0},edges={removed:0,created:0,surviving:0,recreated:0};
 for(const s of S)for(const c of candidates(graphOf(s))){count(candidateCounts,c.rule);if(c.admitted)computed.add(key([s,c.rule,c.binding]));else count(blocked,c.rule+":"+c.reason);}
 need(computed.size===actual.size&&[...computed].every(x=>actual.has(x)),"exact admitted binding correspondence");
 for(const [s,r,b,t] of aa){
  need(S.has(s)&&S.has(t),"endpoint identity");const w=witness(s,r,b),g=graphOf(t),src=graphOf(s);
  need(key(w.target_graph)===key(g),"target effect correspondence");
  need(w.survivor_nodes.every(n=>g.nodes.includes(n))&&w.survivor_edges.every(e=>g.edges.includes(e)),"survivor range");
  need(w.survivor_nodes.length+w.removed_nodes.length===src.nodes.length&&w.survivor_edges.length+w.erased_edges.length===src.edges.length,"source partition");
  need(w.survivor_nodes.length+w.created_nodes.length===g.nodes.length&&w.survivor_edges.length+w.created_edges.length===g.edges.length,"target partition");
  const x=effects[r]??={occurrences:0,process_aliases:0,self:0,recreated_edges:0,orphan_values_removed:0,created_objects:0,removed_objects:0,suppressed_bypass:0};
  x.occurrences++;const v=b.split(",");if(r==="del-proc"?new Set(v).size<3:r!=="create-msg"&&v[0]===v[2])x.process_aliases++;
  if(s===t)x.self++;
  x.recreated_edges+=w.edge_recreated.length;x.orphan_values_removed+=w.removed_nodes.filter(n=>n.startsWith("V")).length;x.created_objects+=w.created_nodes.length;x.removed_objects+=w.removed_nodes.filter(n=>!n.startsWith("V")).length;
  if(r==="del-proc"&&v.every(i=>i===v[0]))x.suppressed_bypass++;
  nodes.removed+=w.removed_nodes.length;nodes.created+=w.created_nodes.length;nodes.surviving+=w.survivor_nodes.length;
  edges.removed+=w.erased_edges.length;edges.created+=w.created_edges.length;edges.surviving+=w.survivor_edges.length;edges.recreated+=w.edge_recreated.length;
  const sample=r==="forward"&&s===t?"modifying_self":r==="del-proc"&&v.every(i=>i===v[0])?"singleton_delete":r==="del-proc"&&v[0]===v[2]?"two_process_delete":r==="leader"&&v[0]===v[2]?"singleton_election":r==="create-msg"?"creator":w.removed_nodes.some(n=>n.startsWith("V"))?"orphan_value":null;
  if(sample&&!examples[sample])examples[sample]={...w,target:t};
 }
 const native=JSON.parse(d["GROOVE-G03.3.4b-witness-semantics-result.json"]);need(native.status==="PASS_SCOPED_WITNESS_SEMANTICS"&&native.counts.collapse_commuting_diagrams===3816,"prior evidence boundary");
 return {states:S.size,occurrences:aa.length,candidateCounts,blocked,effects,nodes,edges,examples,prior_native_counts:native.counts,authority:{production:false,authorizes_new_execution:false,mdp_hold:"UNCHANGED"}};
}
function exercise(d,result){
 const tests=[],need=(x,m)=>{if(!x)throw Error(m)},copy=x=>JSON.parse(JSON.stringify(x));
 // Compare exact effect fields on a fixed reconstructed witness; not a native witness verifier.
 const verify=(w)=>{const expected=witness(w.source,w.rule,w.binding);for(const k of Object.keys(expected))if(JSON.stringify(expected[k])!==JSON.stringify(w[k]))throw Error("witness "+k);if(JSON.stringify(graphOf(w.target))!==JSON.stringify(w.target_graph))throw Error("target effect correspondence");};
 for(const w of Object.values(result.examples))verify(w);
 const cases=[
 ["missing matched edge","modifying_self",w=>w.matched_edges.pop(),"witness matched_edges"],
 ["missing guard","modifying_self",w=>w.conditions=[],"witness conditions"],
 ["false guard","modifying_self",w=>w.conditions[0].value=false,"witness conditions"],
 ["off-graph Boolean promoted to stored","modifying_self",w=>w.conditions[0].stored=true,"witness conditions"],
 ["recreated edge treated as survivor","modifying_self",w=>w.survivor_edges.push(w.edge_recreated[0]),"witness survivor_edges"],
 ["missing recreated edge","modifying_self",w=>w.edge_recreated=[],"witness edge_recreated"],
 ["invented creator","creator",w=>w.creator_comatch["2"]="M9","witness creator_comatch"],
 ["missing creator","creator",w=>w.creator_comatch={},"witness creator_comatch"],
 ["wrong singleton target","singleton_delete",w=>w.target=w.source,"target effect correspondence"],
 ["invented bypass edge","singleton_delete",w=>w.created_edges.push(JSON.stringify(["P1","next","P1"])),"witness created_edges"],
 ["removed node treated as survivor","singleton_delete",w=>w.survivor_nodes.push("P1"),"witness survivor_nodes"],
 ["anchor substitution","creator",w=>w.anchor_nodes[0]="P9","witness anchor_nodes"],
 ["wrong target graph","singleton_election",w=>w.target_graph.edges.pop(),"witness target_graph"]
 ];
 for(const [name,example,mut,expected] of cases){const w=copy(result.examples[example]);mut(w);let actual="NOT_REJECTED";try{verify(w)}catch(e){actual=e.message;}need(actual===expected,name+" "+actual);tests.push({name,expected,actual,rejected:true});}
 for(const [name,s,r,b] of [["NAC blocks repeated creation","1|0|1000","create-msg","1"],["held message blocks deletion","1|0|1000","del-proc","1,1,1"],["false forwarding guard","1|0|1000","forward","1,1,1"],["wrong process binding","1|0|0000","del-proc","1,2,1"]]){let actual="NOT_REJECTED";try{witness(s,r,b)}catch(e){actual=e.message;}need(actual==="inadmissible match",name);tests.push({name,expected:"inadmissible match",actual,rejected:true});}
 const inputCases=[["missing action",x=>x.split("\n").slice(1).join("\n"),"carrier census"],["wrong target",x=>x.replace("create-msg\t1\t1234|0|1000","create-msg\t1\t1234|0|0200"),"target effect correspondence"],["wrong binding",x=>x.replace("create-msg\t1\t1234|0|1000","create-msg\t2\t1234|0|1000"),"occurrence identity"]];
 for(const [name,mut,expected] of inputCases){let actual="NOT_REJECTED";try{calculate({...d,"modern-reachable-actions.tsv":mut(d["modern-reachable-actions.tsv"])})}catch(e){actual=e.message;}need(actual===expected,name+" "+actual);tests.push({name,expected,actual,rejected:true});}
 return tests;
}
if(require.main===module){const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),d={};for(const [n,p] of Object.entries(pins)){const b=fs.readFileSync(path.join(__dirname,n));if(crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')!==p)throw Error('pin '+n);d[n]=b.toString('utf8');}const result=calculate(d);console.log(JSON.stringify({result,tests:exercise(d,result)},null,2));}
module.exports={graphOf,candidates,witness,calculate,exercise};
