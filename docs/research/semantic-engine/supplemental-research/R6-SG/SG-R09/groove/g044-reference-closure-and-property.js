'use strict';
// G04.4 reference closure, not native or production authority.
const pins={
  "g043-reconstructed-rewrite-witness-receipt.json": "5a5586fdc677016da3264d115adea64913a843fc",
  "modern-reachable-states.tsv": "f4d9b4a7326cc3d37a65a855233656d8bd11fa90",
  "modern-reachable-actions.tsv": "91f74937e9d296bde24142bdc0868f638d967ad7",
  "modern-reachable-properties.tsv": "930ff557f5e2dbb4035be7659214ddf70f14e634",
  "modern-reachable-completion.tsv": "7d362ef862ce3152d97277021307be348a9f6919",
  "historical-strict-dangling-reference-relation.json": "502296b81330c12f25c8f73930865018dbff3468",
  "GROOVE-G03.3.5-consolidated-closure-dossier.md": "cf52e5ba128ad407fa7e1416bf9085c7baf21e7e",
  "GROOVE-G02.3e-hosted-closure-result.md": "b22b79805b384444c1bb54708219c2b7a3bcc59e",
  "GROOVE-G03.3.4b-witness-semantics-result.json": "5375f2fa3120a28b7b859277cfc54c6a0686900b",
  "GROOVE-G03.3.3-hosted-closure-result.md": "0be0e3262bce2af975abda312ada1549d27095fb"
};
function need(ok,msg){if(!ok)throw Error(msg)}
const key=JSON.stringify;
function equalRows(a,b){return key(a.map(key).sort())===key(b.map(key).sort())}
function parse(k){
 const [p,e,o]=k.split("|"),P=p==="-"?[]:[...p].map(Number),h=[...o].map(Number),b=Number(e);
 need(/^(?:-|1?2?3?4?)\|[01]\|[0-4]{4}$/.test(k)&&p!==""&&(!b||P.length>0)&&h.every((v,i)=>!v||P.includes(v)&&v>=i+1),"state domain");
 return {P,b,h};
}
function encode(P,b,h){return (P.join("")||"-")+"|"+b+"|"+h.join("")}
function successors(k,profile){
 const {P,b,h}=parse(k),out=[],next=new Map(P.slice(0,-1).map((u,i)=>[u,P[i+1]]));if(P.length&&!b)next.set(P.at(-1),P[0]);
 const follower=v=>!b||v!==P[0];
 function emit(rule,binding,Q=P,e=b,H=h){out.push([k,rule,binding.join(","),encode(Q,e,H)])}
 function owner(i,v){const H=h.slice();H[i-1]=v;return H}
 for(const u of P)if(!h[u-1])emit("create-msg",[u],P,b,owner(u,u));
 if(profile==="modern")for(const [u,v] of next){if(follower(v)&&next.has(v)&&!h.includes(v))emit("del-proc",[u,v,next.get(v)],P.filter(x=>x!==v),b,h);}
 for(let i=1;i<=4;i++){const u=h[i-1],v=next.get(u);if(v===undefined)continue;
  if(follower(v)&&i<v)emit("forward",[u,i,v],P,b,owner(i,v));
  if(i>v)emit("discard",[u,i,v],P,b,owner(i,0));
  if(follower(v)&&i===v)emit("leader",[u,i,v],P,1,owner(i,0));
 }
 return out;
}
function properties(k){
 const {P,b,h}=parse(k);
 return {hasLeader:b?["P"+P[0]]:[],hasMsg:h.flatMap((v,i)=>v?["M"+(i+1)]:[]),twoLeaders:[]};
}
function explore(profile){
 const root="1234|0|0000",states=[root],rank=new Map([[root,0]]),parent=new Map(),edges=[];
 for(let i=0;i<states.length;i++){need(states.length<=50000&&edges.length<=500000,"reference resource guard");const s=states[i];for(const e of successors(s,profile)){edges.push(e);if(!rank.has(e[3])){rank.set(e[3],rank.get(s)+1);parent.set(e[3],e);states.push(e[3]);}}}
 return {root,states,rank,parent,edges};
}
function snapshot(model,k){
 const states=model.states.filter(s=>model.rank.get(s)<=k),expanded=states.filter(s=>model.rank.get(s)<k),E=new Set(expanded);
 return {root:model.root,states,expanded,edges:model.edges.filter(e=>E.has(e[0]))};
}
function inspect(snapshot,profile,claimClosed=false){
 const S=new Set(snapshot.states),X=new Set(snapshot.expanded),seen=new Set([snapshot.root]),todo=[snapshot.root],out=new Map();
 need(snapshot.root==="1234|0|0000"&&S.has(snapshot.root)&&S.size===snapshot.states.length&&X.size===snapshot.expanded.length&&[...X].every(s=>S.has(s)),"snapshot inventory");
 need(new Set(snapshot.edges.map(key)).size===snapshot.edges.length,"duplicate occurrence");
 for(const e of snapshot.edges){need(e.length===4&&S.has(e[0])&&S.has(e[3])&&X.has(e[0]),"snapshot endpoint or expansion scope");if(!out.has(e[0]))out.set(e[0],[]);out.get(e[0]).push(e);}
 for(const s of X)need(equalRows(out.get(s)||[],successors(s,profile)),"expanded successor completeness");
 for(let i=0;i<todo.length;i++)for(const e of out.get(todo[i])||[])if(!seen.has(e[3])){seen.add(e[3]);todo.push(e[3]);}
 need(seen.size===S.size,"snapshot reachability");
 const frontier=[...S].filter(s=>!X.has(s)),dead=[...X].filter(s=>!(out.get(s)||[]).length);
 const closed=frontier.length===0;
 if(claimClosed)need(closed,"unresolved frontier");
 return {closed,frontier,dead,states:S.size,expanded:X.size,occurrences:snapshot.edges.length};
}
function quantify(snapshot,profile,checked,property,mode){
 // Verify every supplied local truth/candidate record before using it. Missing evaluation is unknown.
 const info=inspect(snapshot,profile),S=new Set(snapshot.states),truth=new Map();
 for(const x of checked){need(S.has(x.state)&&!truth.has(x.state)&&typeof x.truth==="boolean","property evaluation inventory");
  const expected=properties(x.state)[property];need(Array.isArray(expected),"property vocabulary");
  need(x.truth===(expected.length>0)&&equalRows(x.candidates,expected),"local property evidence");
  truth.set(x.state,x.truth);
 }
 need(["exists","none"].includes(mode),"query quantifier");
 const positive=[...truth].find(([s,v])=>v);
 if(positive)return {value:mode==="exists"?"TRUE":"FALSE",witness:positive[0],basis:"VERIFIED_REACHABLE_POSITIVE_WITNESS"};
 if(info.closed&&truth.size===S.size)return {value:mode==="exists"?"FALSE":"TRUE",basis:"CLOSED_REACHABLE_SCOPE_AND_COMPLETE_LOCAL_EVALUATION"};
 return {value:"UNKNOWN",basis:"INCOMPLETE_EXPLORATION_OR_PROPERTY_EVALUATION"};
}
function evaluations(snap,property){return snap.states.map(state=>{const candidates=properties(state)[property];return {state,candidates,truth:candidates.length>0}})}
function calculate(d){
 const prior=JSON.parse(d["g043-reconstructed-rewrite-witness-receipt.json"]);need(prior.status==="PASS_SCOPED_RECONSTRUCTED_REWRITE_WITNESS_CONTRACT"&&prior.production===false&&prior.authorizes_new_execution===false&&prior.mdp_hold==="UNCHANGED","authority boundary");
 const rows=n=>d[n].trimEnd().split("\n").map(x=>x.split("\t")),S=rows("modern-reachable-states.tsv"),A=rows("modern-reachable-actions.tsv"),Q=rows("modern-reachable-properties.tsv"),C=rows("modern-reachable-completion.tsv");
 const h=JSON.parse(d["historical-strict-dangling-reference-relation.json"]),modern=explore("modern"),historical=explore("historical");
 const embed=s=>"1234|"+s[0]+"|"+s.split(",").slice(1).join("");
 const histKey=s=>s.split("|").slice(1).join("|").replace("|",",").split(",").flatMap((v,i)=>i===0?[v]:[...v]).join(",");
 need(equalRows(modern.states,S.map(x=>x[0])),"modern carrier correspondence");
 need(equalRows(modern.edges,A),"modern occurrence correspondence");
 need(equalRows(historical.states,h.states.map(x=>embed(x.key))),"historical carrier correspondence");
 need(equalRows(historical.edges.map(([s,r,b,t])=>[histKey(s),r,Number(b.split(",")[r==="create-msg"?0:1]),histKey(t)]),h.arcs.map(x=>[x.source,x.rule,x.message,x.target])),"historical occurrence correspondence");
 const root=S.filter(x=>x[0]===modern.root);need(root.length===1&&root[0].length===6&&root[0][4]==="0"&&root[0][5]==="-","root certificate");
 const actionKeys=new Set(A.map(key));
 for(const x of S){const s=x[0],r=Number(x[4]),p=properties(s);need(r===modern.rank.get(s),"shortest rank certificate");
  need([p.hasLeader.length,p.hasMsg.length,p.twoLeaders.length].every((v,i)=>String(v)===x[i+1]),"property candidate census");
  if(s!==modern.root)need(x.length===9&&x[8]===s&&actionKeys.has(key(x.slice(5)))&&modern.rank.get(x[5])===r-1,"parent occurrence certificate");
 }
 const props=["hasLeader","hasMsg","twoLeaders"],modernProps=modern.states.flatMap(s=>props.flatMap(p=>properties(s)[p].length?[[s,p,s]]:[]));
 need(equalRows(modernProps,Q),"modern property support");
 for(const x of h.states){const s=embed(x.key),p=properties(s);need(props.every(k=>x.properties[k]===(p[k].length>0))&&x.transformer_outdegree===successors(s,"historical").length,"historical property/outdegree census");}
 const full=snapshot(modern,Infinity),old=snapshot(historical,Infinity),closed=inspect(full,"modern",true),hclosed=inspect(old,"historical",true);
 need(equalRows(closed.dead.map(s=>[s,"deadlock-completion",s]),C),"completion domain");
 const max=Math.max(...modern.rank.values()),sweep=[];
 for(let k=0;k<=max+1;k++){const snap=snapshot(modern,k),v=inspect(snap,"modern");sweep.push({depth:k,discovered:v.states,expanded:v.expanded,occurrences:v.occurrences,open:v.frontier.length,false_deadlocks:v.frontier.filter(s=>successors(s,"modern").length>0).length,verified_deadlocks:v.dead.length,leader_states:snap.states.filter(s=>properties(s).hasLeader.length).length,leader_exists:quantify(snap,"modern",evaluations(snap,"hasLeader"),"hasLeader","exists"),two_leaders_absent:quantify(snap,"modern",evaluations(snap,"twoLeaders"),"twoLeaders","none")});}
 const last=snapshot(modern,max),lastInfo=inspect(last,"modern"),missing=modern.edges.filter(e=>lastInfo.frontier.includes(e[0]));
 need(last.states.length===modern.states.length&&missing.length===3&&lastInfo.frontier.length===2&&missing.every(e=>last.states.includes(e[3])),"state saturation discriminator");
 const native=JSON.parse(d["GROOVE-G03.3.4b-witness-semantics-result.json"]),hist={};
 for(const s of modern.states)for(const p of props){const label=p+"|"+properties(s)[p].length;hist[label]=(hist[label]||0)+1;}
 need(equalRows(Object.entries(hist),Object.entries(native.property_candidate_histogram)),"native recorded candidate histogram");
 const census={};for(const p of props){const v=modern.states.map(s=>properties(s)[p].length);census[p]={local_evaluations:v.length,true_states:v.filter(n=>n>0).length,false_states:v.filter(n=>!n).length,candidates:v.reduce((a,b)=>a+b,0),multiple_candidate_states:v.filter(n=>n>1).length};}
 const early=snapshot(modern,4),positive=snapshot(modern,5),all=evaluations(full,"twoLeaders"),cases={
 no_leader_found_at_depth4:quantify(early,"modern",evaluations(early,"hasLeader"),"hasLeader","exists"),
 leader_found_at_depth5:quantify(positive,"modern",evaluations(positive,"hasLeader"),"hasLeader","exists"),
 no_two_leaders_with_one_evaluation_missing:quantify(full,"modern",all.slice(1),"twoLeaders","none"),
 no_two_leaders_closed:quantify(full,"modern",all,"twoLeaders","none"),
 no_leader_closed:quantify(full,"modern",evaluations(full,"hasLeader"),"hasLeader","none")
 };
 return {modern:{states:closed.states,occurrences:closed.occurrences,deadlocks:closed.dead.length,parents:S.length-1,max_rank:max},historical:{states:hclosed.states,occurrences:hclosed.occurrences,deadlocks:hclosed.dead.length,max_rank:Math.max(...historical.rank.values())},sweep,last_frontier:lastInfo.frontier,missing_occurrences:missing,property_census:census,property_histogram:hist,property_query_examples:cases,model_scope:"Finite compact mathematical oracle using inherited rule assumptions, not native execution",authority:{production:false,authorizes_new_execution:false,mdp_hold:"UNCHANGED"}};
}
function exercise(d,result){
 const m=explore("modern"),full=snapshot(m,Infinity),copy=x=>JSON.parse(key(x)),tests=[];
 function reject(name,expected,fn){let actual="NOT_REJECTED";try{fn()}catch(e){actual=e.message}need(actual===expected,name+" "+actual);tests.push({name,expected,actual,rejected:true});}
 reject("all states but frontier open","unresolved frontier",()=>inspect(snapshot(m,15),"modern",true));
 reject("all states falsely marked expanded","expanded successor completeness",()=>{const p=snapshot(m,15);p.expanded=p.states.slice();inspect(p,"modern",true)});
 reject("missing occurrence in expanded state","expanded successor completeness",()=>{const p=copy(full);p.edges.pop();inspect(p,"modern",true)});
 reject("same-count swapped bindings","expanded successor completeness",()=>{const p=copy(full),a=p.edges.find(e=>e[0]===m.root&&e[1]==="create-msg"&&e[2]==="1"),b=p.edges.find(e=>e[0]===m.root&&e[1]==="create-msg"&&e[2]==="2");[a[2],b[2]]=[b[2],a[2]];inspect(p,"modern",true)});
 reject("duplicate occurrence","duplicate occurrence",()=>{const p=copy(full);p.edges.push(p.edges[0]);inspect(p,"modern")});
 reject("unknown target","snapshot endpoint or expansion scope",()=>{const p=copy(full);p.edges[0][3]="unknown";inspect(p,"modern")});
 reject("unreachable extra unexpanded state","snapshot reachability",()=>{const p=snapshot(m,1);p.states.push("1234|1|4444");inspect(p,"modern")});
 reject("false local negative","local property evidence",()=>{const p=copy(evaluations(full,"hasMsg")),x=p.find(x=>x.truth);x.truth=false;x.candidates=[];quantify(full,"modern",p,"hasMsg","none")});
 reject("one representative promoted to complete enumeration","local property evidence",()=>{const p=copy(evaluations(full,"hasMsg")),x=p.find(x=>x.candidates.length>1);x.candidates=x.candidates.slice(0,1);quantify(full,"modern",p,"hasMsg","none")});
 reject("duplicate local property evaluation","property evaluation inventory",()=>{const p=evaluations(full,"hasMsg");p.push(p[0]);quantify(full,"modern",p,"hasMsg","none")});
 reject("corrupt parent rank","shortest rank certificate",()=>{const n="modern-reachable-states.tsv";calculate({...d,[n]:d[n].replace("-|0|0000\t0\t0\t0\t4\t","-|0|0000\t0\t0\t0\t3\t")})});
 reject("missing property support","modern property support",()=>{const n="modern-reachable-properties.tsv";calculate({...d,[n]:d[n].split("\n").slice(1).join("\n")})});
 reject("artificial completion promoted to other role","completion domain",()=>{const n="modern-reachable-completion.tsv";calculate({...d,[n]:d[n].replace("deadlock-completion","forward")})});
 reject("MDP hold escalation","authority boundary",()=>{const n="g043-reconstructed-rewrite-witness-receipt.json",v=JSON.parse(d[n]);v.mdp_hold="RESUMED";calculate({...d,[n]:key(v)})});
 const expectations={no_leader_found_at_depth4:"UNKNOWN",leader_found_at_depth5:"TRUE",no_two_leaders_with_one_evaluation_missing:"UNKNOWN",no_two_leaders_closed:"TRUE",no_leader_closed:"FALSE"};
 const decisions=Object.entries(expectations).map(([name,value])=>{const actual=result.property_query_examples[name].value;need(actual===value,name);return {name,expected:value,actual,passed:true}});
 return {rejected:tests,decisions};
}
if(require.main===module){const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),d={};for(const [n,p] of Object.entries(pins)){const b=fs.readFileSync(path.join(__dirname,n));if(crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')!==p)throw Error('pin '+n);d[n]=b.toString('utf8');}const result=calculate(d);console.log(JSON.stringify({result,tests:exercise(d,result)},null,2));}
module.exports={successors,properties,explore,snapshot,inspect,quantify,calculate,exercise};
