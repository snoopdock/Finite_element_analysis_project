/* G02.4b finite temporal reference. Node.js stdlib only. */
function temporal(contract,ref){
"use strict";
const checks={},test=(ok,msg)=>{if(!ok)throw Error(msg);checks[msg]=(checks[msg]||0)+1;},reject=(fn,msg)=>{let b=false;try{fn()}catch(e){b=true}test(b,msg);};
const S=new Set(ref.states.map(x=>x.key)), sorted=x=>[...x].sort(), eq=(a,b)=>a.size===b.size&&[...a].every(x=>b.has(x)), diff=(a,b)=>new Set([...a].filter(x=>!b.has(x))), intersect=(a,b)=>new Set([...a].filter(x=>b.has(x))), union=(a,b)=>new Set([...a,...b]), initial=contract.baseline.initial;
const B=contract.baseline, props=new Map(ref.states.map(x=>[x.key,x.properties]));
const tuple=s=>s.split(",").map(Number), edgeKey=e=>JSON.stringify([e.source,e.rule,e.message,e.target,e.role]);
const trans=ref.arcs.map(e=>({...e,role:"transformer"}));
test(S.size===ref.states.length&&S.has(initial),"unique initial carrier");
test(S.size===B.states&&trans.length===B.transformer_arcs,"pinned cardinalities");
const prod=new Set(), expected=new Set();
for(let b=0;b<=1;b++)for(const a of [0,1,2,3,4])for(const c of [0,2,3,4])for(const d of [0,3,4])for(const e of [0,4]){
 const s=[b,a,c,d,e];prod.add(s.join(","));
 for(let j=1;j<=4;j++){let t=s.slice(),rule;if(!s[j]){rule="create-msg";t[j]=j}else if(s[j]<4){rule="forward";t[j]++}else if(!b&&j>1){rule="discard";t[j]=0}else if(!b&&j===1){rule="leader";t[j]=0;t[0]=1}else continue;expected.add(edgeKey({source:s.join(","),rule,message:j,target:t.join(","),role:"transformer"}));}
}
test(eq(prod,S)&&eq(expected,new Set(trans.map(edgeKey)))&&expected.size===trans.length,"exact qualified product relation");
for(const x of ref.states){let t=tuple(x.key);test(x.phase===t[0]&&x.owners.join(",")===t.slice(1).join(",")&&x.properties.hasLeader===!!t[0]&&x.properties.hasMsg===t.slice(1).some(Boolean)&&x.properties.twoLeaders===false,"predicate and carrier integrity");test(x.transformer_outdegree===trans.filter(e=>e.source===x.key).length,"transformer census integrity");}
const D=new Set([...S].filter(s=>!trans.some(e=>e.source===s)));
test(eq(D,new Set([B.transformer_deadlock])),"raw transformer deadlock");
const loops=[];for(const s of sorted(S))for(const p of ["hasLeader","hasMsg","twoLeaders"])if(props.get(s)[p])loops.push({source:s,rule:p,message:null,target:s,role:"property"});
test(loops.length===B.property_loops,"property census");
const completion=[...D].map(s=>({source:s,rule:"@completion",message:null,target:s,role:"completion"}));
const full=[...trans,...loops], rawNativeDeadlock=new Set([...S].filter(s=>!full.some(e=>e.source===s)));
const atoms={hasLeader:new Set([...S].filter(s=>props.get(s).hasLeader)),hasMsg:new Set([...S].filter(s=>props.get(s).hasMsg)),twoLeaders:new Set(),transformerDeadlock:D,nativeDeadlock:rawNativeDeadlock,true:S,false:new Set()};
function model(name,edges,carrier=S,start=initial){
 const out=new Map([...carrier].map(s=>[s,[]])),keys=new Set();
 for(const e of edges){if(!carrier.has(e.source)||!carrier.has(e.target)||keys.has(edgeKey(e)))throw Error("invalid edge");keys.add(edgeKey(e));out.get(e.source).push(e);}
 for(const a of out.values())a.sort((x,y)=>edgeKey(x).localeCompare(edgeKey(y)));
 if([...out.values()].some(a=>!a.length))throw Error("non-total model");
 if(!carrier.has(start))throw Error("unknown initial");
 return {name,edges,out,keys,S:carrier,start};
}
function profile(name,edges){const target=name==="N"?full:[...trans,...completion];if(edges.length!==target.length||!eq(new Set(edges.map(edgeKey)),new Set(target.map(edgeKey))))throw Error("incorrect profile relation");return model(name,edges);}
const N=profile("N",full),T=profile("T",[...trans,...completion]);
function bfs(m,start,goal,allowed=m.S){if(!allowed.has(start))return null;const q=[start],p=new Map([[start,null]]);for(let i=0;i<q.length;i++){const s=q[i];if(goal(s)){let a=[],v=s;while(p.get(v)){const e=p.get(v);a.push(e);v=e.source;}return a.reverse();}for(const e of m.out.get(s))if(allowed.has(e.target)&&!p.has(e.target)){p.set(e.target,e);q.push(e.target);}}return null;}
for(const m of [N,T])test([...S].every(s=>bfs(m,initial,x=>x===s)!==null),"all states reachable");
function parse(input){
 const tok=input.match(/<->|->|<-|AG|AF|AX|EG|EF|EX|[()!&|]|[A-Za-z_][A-Za-z_0-9]*/g)||[];
 if(tok.join("")!==input.replace(/\s+/g,""))throw Error("unsupported syntax");
 let i=0;
 function unary(){let t=tok[i++];if(t==="("){let x=expr(0);if(tok[i++]!==")")throw Error("missing )");return x;}if(t==="!"||["AG","AF","AX","EG","EF","EX"].includes(t))return [t,unary()];if(t==="A"||t==="E"){if(tok[i++]!=="(")throw Error("until (");const l=expr(0);if(tok[i++]!=="U")throw Error("until U");const r=expr(0);if(tok[i++]!==")")throw Error("until )");return [t+"U",l,r];}if(!t||!Object.prototype.hasOwnProperty.call(atoms,t))throw Error("unknown atom "+t);return ["atom",t];}
 const prec={"<->":1,"->":2,"<-":2,"|":3,"&":4};
 function expr(min){let a=unary();while(prec[tok[i]]>=min&&prec[tok[i]]!==undefined){const op=tok[i++];a=[op,a,expr(prec[op]+(op==="->"?0:1))];}return a;}
 const a=expr(0);if(i!==tok.length)throw Error("trailing tokens");return a;
}
function scc(m,allowed){
 // Kosaraju: independent of CTL fixed point; finite graph, iterative DFS.
 const seen=new Set(),order=[],rev=new Map([...allowed].map(s=>[s,[]]));
 for(const s of allowed)for(const e of m.out.get(s))if(allowed.has(e.target))rev.get(e.target).push(s);
 for(const root of sorted(allowed))if(!seen.has(root)){seen.add(root);const stack=[[root,0,m.out.get(root).filter(e=>allowed.has(e.target))]];while(stack.length){let f=stack[stack.length-1];if(f[1]<f[2].length){let t=f[2][f[1]++].target;if(!seen.has(t)){seen.add(t);stack.push([t,0,m.out.get(t).filter(e=>allowed.has(e.target))]);}}else{order.push(f[0]);stack.pop();}}}
 const assigned=new Set(),comps=[];for(const root of order.reverse())if(!assigned.has(root)){const a=[root];assigned.add(root);for(let i=0;i<a.length;i++)for(const s of rev.get(a[i]))if(!assigned.has(s)){assigned.add(s);a.push(s);}comps.push(new Set(a));}
 test(assigned.size===allowed.size&&comps.reduce((n,x)=>n+x.size,0)===allowed.size,"SCC partition");
 for(const c of comps){const root=sorted(c)[0];test([...c].every(s=>bfs(m,root,x=>x===s,c)!==null&&bfs(m,s,x=>x===root,c)!==null),"SCC mutual reachability");}
 return comps;
}
const cyclic=(m,c)=>c.size>1||[...c].some(s=>m.out.get(s).some(e=>e.target===s));
function ctl(m,ast,labels=atoms){const trace=[];const pre=(x,all)=>new Set([...m.S].filter(s=>all?m.out.get(s).every(e=>x.has(e.target)):m.out.get(s).some(e=>x.has(e.target))));
 function fix(op,seed,step){let x=new Set(seed),rounds=[sorted(x)];for(let i=0;i<=m.S.size;i++){const y=step(x);if(eq(x,y)){trace.push({operator:op,iterations:rounds});return x;}test(op[1]==="G"?[...y].every(s=>x.has(s)):[...x].every(s=>y.has(s)),"monotone fixed point");x=y;rounds.push(sorted(x));}throw Error("fixed point bound");}
 function ev(a){const [op,l,r]=a;if(op==="atom"){if(!labels[l])throw Error("unsupported atom");return new Set(labels[l]);}const p=ev(l),q=r?ev(r):null;
 if(op==="!")return diff(m.S,p);if(op==="&")return intersect(p,q);if(op==="|")return union(p,q);if(op==="->")return union(diff(m.S,p),q);if(op==="<-")return union(diff(m.S,q),p);if(op==="<->")return union(intersect(p,q),intersect(diff(m.S,p),diff(m.S,q)));
 if(op==="EX"||op==="AX")return pre(p,op==="AX");
 if(op==="EF"||op==="AF"||op==="EU"||op==="AU"){const until=op[1]==="U",goal=until?q:p,guard=until?p:m.S;return fix(op,goal,x=>union(goal,intersect(guard,pre(x,op[0]==="A"))));}
 if(op==="EG"||op==="AG")return fix(op,m.S,x=>intersect(p,pre(x,op==="AG")));throw Error("unsupported CTL "+op);
 }const result=ev(ast);return {result,trace};}
const actions=contract.fair_actions;
function taken(e,a){const t=tuple(e.source);return e.role==="transformer"&&e.rule===a.rule&&e.message===a.message&&t[0]===a.phase&&t[1]===a.owner;}
const enabled=(m,s,a)=>m.out.get(s).some(e=>taken(e,a));
function justice(m,c){const states=sorted(c),edges=states.flatMap(s=>m.out.get(s).filter(e=>c.has(e.target)));return actions.map(a=>{let disabled=states.find(s=>!enabled(m,s,a)),takenEdge=edges.find(e=>taken(e,a));return {action:a,disabled:disabled??null,taken:takenEdge??null,met:disabled!==undefined||takenEdge!==undefined};});}
function findCycle(m,c,root){for(const e of m.out.get(root))if(c.has(e.target)){const p=bfs(m,e.target,s=>s===root,c);if(p!==null)return [e,...p];}throw Error("no cycle");}
function walk(m,c,root,fair){if(!fair)return findCycle(m,c,root);let at=root,es=[];for(const j of justice(m,c)){if(!j.met)throw Error("unfair SCC");const t=j.disabled??j.taken.source;es.push(...bfs(m,at,s=>s===t,c));at=t;if(j.disabled===null){es.push(j.taken);at=j.taken.target;}}es.push(...bfs(m,at,s=>s===root,c));return es.length?es:findCycle(m,c,root);}
function infinite(m,prefix,cycle){let at=m.start;for(const e of prefix){test(e.source===at&&m.keys.has(edgeKey(e)),"prefix edge validation");at=e.target;}const root=at;test(cycle.length>0,"nonempty lasso cycle");for(const e of cycle){test(e.source===at&&m.keys.has(edgeKey(e)),"cycle edge validation");at=e.target;}test(at===root,"lasso closes");const jf=actions.map(a=>({action:a,continuouslyEnabled:cycle.every(e=>enabled(m,e.source,a)),taken:cycle.some(e=>taken(e,a))}));return {prefix,cycle,loopEntry:root,fair:jf.every(x=>!x.continuouslyEnabled||x.taken),justice:jf,propositionTrace:[...prefix,...cycle].map(e=>({state:e.source,hasLeader:atoms.hasLeader.has(e.source),hasMsg:atoms.hasMsg.has(e.source),twoLeaders:false,transformerDeadlock:D.has(e.source)}))};}
function scan(m,allowed,reachAllowed,fair){
 const comps=scc(m,allowed),records=[];let witness=null;
 for(const c of comps){const root=sorted(c)[0],isCycle=cyclic(m,c),p=bfs(m,m.start,s=>s===root,reachAllowed),j=justice(m,c),eligible=isCycle&&p!==null&&(!fair||j.every(x=>x.met));records.push({states:sorted(c),cyclic:isCycle,reachable:p!==null,justice:j,eligible});if(eligible&&witness===null){witness=infinite(m,p,walk(m,c,root,fair));if(fair)test(witness.fair,"fair accepting walk");}}
 return {records,witness};
}
function extend(m,prefix){const start=prefix.length?prefix[prefix.length-1].target:m.start;for(const c of scc(m,m.S))if(cyclic(m,c)){const root=sorted(c)[0],p=bfs(m,start,s=>s===root);if(p!==null)return infinite(m,[...prefix,...p],findCycle(m,c,root));}throw Error("no infinite extension");}
const H=atoms.hasLeader,M=atoms.hasMsg,noH=diff(S,H);
function ltl(m,id,fair=false){
 let bad=null,certificate={};
 if(id==="LTL-02"||id==="LTL-03"){const z=scan(m,noH,id==="LTL-02"?noH:S,fair);bad=z.witness;certificate={kind:"induced-SCC",components:z.records};}
 else if(fair)throw Error("unsupported fair formula");
 else if(id==="LTL-01"||id==="LTL-06"){const target=id==="LTL-01"?atoms.twoLeaders:D,p=bfs(m,initial,s=>target.has(s));if(p!==null)bad=extend(m,p);certificate={kind:"reachable-violations",states:sorted(target)};}
 else if(id==="LTL-04"){const pairs=[];for(const h of sorted(H)){const p=bfs(m,h,s=>!H.has(s));if(p!==null){pairs.push(h);if(!bad)bad=extend(m,[...bfs(m,initial,s=>s===h),...p]);}}certificate={kind:"post-leader-reachability",violatingStarts:pairs};}
 else if(id==="LTL-05"){const es=m.edges.filter(e=>H.has(e.source)&&!M.has(e.source)&&!M.has(e.target));if(es.length)bad=extend(m,[...bfs(m,initial,s=>s===es[0].source),es[0]]);certificate={kind:"offending-edges",edges:es};}
 else throw Error("unsupported LTL "+id);
 // Evaluate declared formulas directly on the ultimately periodic trace.
 if(bad){const es=[...bad.prefix,...bad.cycle,...bad.cycle],ss=es.map(e=>e.source);let violates;
 switch(id){case"LTL-01":violates=ss.some(s=>atoms.twoLeaders.has(s));break;case"LTL-02":violates=ss.every(s=>!H.has(s));break;case"LTL-03":violates=bad.cycle.every(e=>!H.has(e.source));break;case"LTL-04":violates=ss.some((s,i)=>H.has(s)&&ss.slice(i).some(t=>!H.has(t)));break;case"LTL-05":violates=es.some(e=>H.has(e.source)&&!M.has(e.source)&&!M.has(e.target));break;case"LTL-06":violates=ss.some(s=>D.has(s));break;}test(violates,"lasso violates exact formula");if(fair)test(bad.fair,"fair counterexample");}
 return {verdict:bad===null,certificate,witness:bad};
}
const results={},certificates={},witnesses={};
const ltlForms={"LTL-01":"G !twoLeaders","LTL-02":"F hasLeader","LTL-03":"GF hasLeader","LTL-04":"G (!hasLeader | G hasLeader)","LTL-05":"G (!hasLeader | hasMsg | X hasMsg)","LTL-06":"G !transformerDeadlock"};
for(const m of [N,T]){
 const ef=new Set([...S].filter(s=>bfs(m,s,t=>H.has(t))!==null));test(eq(ef,ctl(m,parse("EF hasLeader")).result),"EF fixed point vs BFS");
 const cs=scc(m,noH).filter(c=>cyclic(m,c));const eg=new Set([...noH].filter(s=>cs.some(c=>bfs(m,s,t=>c.has(t),noH)!==null)));test(eq(eg,ctl(m,parse("EG !hasLeader")).result),"EG fixed point vs SCC");test(eq(diff(S,eg),ctl(m,parse("AF hasLeader")).result),"AF duality");
 for(const p of contract.properties){const k=p.id+"/"+m.name;if(p.logic==="CTL"){const v=ctl(m,parse(p.formula));results[k]={formula:p.formula,verdict:v.result.has(initial),satisfying:v.result.size};certificates[k]={satisfying:sorted(v.result),fixedPoints:v.trace};}
 else{test(ltlForms[p.id]===p.formula,"supported LTL exact syntax");const v=ltl(m,p.id);results[k]={formula:p.formula,verdict:v.verdict};certificates[k]=v.certificate;if(v.witness)witnesses[k]=v.witness;
 if(Object.prototype.hasOwnProperty.call(p.expected,"WF1_"+m.name)){const f=ltl(m,p.id,true),fk=p.id+"/WF1_"+m.name;results[fk]={formula:p.formula,verdict:f.verdict};certificates[fk]=f.certificate;if(f.witness)witnesses[fk]=f.witness;}}
 }
 const allPaths={};for(const s of sorted(S)){const p=bfs(m,s,t=>H.has(t));test(p!==null,"recoverability witness exists");let at=s;for(const e of p){test(e.source===at&&m.keys.has(edgeKey(e)),"recoverability path edge");at=e.target;}test(H.has(at),"recoverability reaches leader");allPaths[s]=p;}witnesses["CTL-02/"+m.name]={fromEveryState:allPaths};
 witnesses["CTL-03/"+m.name]=witnesses["LTL-02/"+m.name];witnesses["CTL-04/"+m.name]=witnesses["LTL-02/"+m.name];if(witnesses["LTL-05/"+m.name])witnesses["CTL-06/"+m.name]=witnesses["LTL-05/"+m.name];
 const dpath=bfs(m,initial,s=>D.has(s));test(dpath!==null,"deadlock reachable");witnesses["CTL-07/"+m.name]={prefix:dpath};
 const elected=extend(m,bfs(m,initial,s=>H.has(s)));test(elected.fair&&elected.cycle.every(e=>H.has(e.source)),"fair nonvacuity");witnesses["fair-nonvacuity/"+m.name]=elected;
 const cycle=[];let at=initial;for(const [r,j] of [["create-msg",2],["forward",2],["forward",2],["discard",2]]){let e=m.out.get(at).find(e=>e.rule===r&&e.message===j);test(!!e,"message2 cycle edge");cycle.push(e);at=e.target;}
 const w=infinite(m,[],cycle);test(!w.fair&&w.cycle.every(e=>e.role==="transformer"&&!H.has(e.source)),"unfair genuine-transformer lasso");const rules=[...new Set(trans.map(e=>e.rule))];const rn=rules.map(r=>({rule:r,continuouslyEnabled:cycle.every(e=>m.out.get(e.source).some(x=>x.rule===r&&x.role==="transformer")),taken:cycle.some(e=>e.rule===r)}));test(rn.every(x=>!x.continuouslyEnabled||x.taken),"rule-name weak fairness insufficient");witnesses["message2-cycle/"+m.name]={...w,ruleNameJustice:rn};
}
for(const p of contract.properties)for(const [name,truth] of Object.entries(p.expected))test(results[p.id+"/"+name].verdict===truth,"frozen prediction agreement");
// Boolean operator full truth tables, mathematically correct independently from native source.
const boolean=[];for(const p of [false,true])for(const q of [false,true])for(const op of ["->","<-","<->"]){const f=p+" "+op+" "+q,v=ctl(N,parse(f)).result,truth=op==="->"?!p||q:op==="<-"?!q||p:p===q;test(eq(v,truth?S:new Set()),"Boolean truth table");boolean.push({formula:f,standard:truth,sourcePrediction:op==="<->"?true:p||q});}
for(const c of contract.native_operator_controls.mandatory)test(ctl(N,parse(c.formula)).result.has(initial)===c.standard,"frozen Boolean control");
// Tiny total synthetic model distinguishes until, next, and greatest fixed points.
const tinyS=new Set(["a","b","c"]),tiny=model("fixture",[{source:"a",target:"b",rule:"x",message:null,role:"fixture"},{source:"a",target:"c",rule:"x",message:null,role:"fixture"},{source:"b",target:"b",rule:"x",message:null,role:"fixture"},{source:"c",target:"c",rule:"x",message:null,role:"fixture"}],tinyS,"a");
const tinyLabels={true:tinyS,false:new Set(),hasLeader:new Set(["b"]),hasMsg:new Set(["a","b"])};
for(const [f,w] of [["E(hasMsg U hasLeader)",["a","b"]],["A(hasMsg U hasLeader)",["b"]],["EX hasLeader",["a","b"]],["AX hasLeader",["b"]],["EG !hasLeader",["a","c"]],["AF hasLeader",["b"]]])test(eq(ctl(tiny,parse(f),tinyLabels).result,new Set(w)),"synthetic CTL semantics");
reject(()=>parse("AG unknown"),"unknown proposition rejected");reject(()=>parse("AG ?hasLeader"),"invalid syntax rejected");reject(()=>ltl(N,"LTL-99"),"unsupported LTL rejected");reject(()=>profile("T",trans),"missing completion rejected");reject(()=>profile("T",[...trans,...completion,loops[0]]),"property loop in T rejected");reject(()=>profile("N",full.slice(1)),"partial relation rejected");reject(()=>profile("T",[...trans,...completion,{source:initial,target:initial,rule:"@completion",message:null,role:"completion"}]),"global stutter rejected");
const perm=profile("N",full.slice().reverse());for(const p of contract.properties.filter(p=>p.logic==="CTL"))test(eq(ctl(perm,parse(p.formula)).result,new Set(certificates[p.id+"/N"].satisfying)),"edge order invariance");
const status="PASS_SCOPED_TEMPORAL_REFERENCE";
return {summary:{status,contract_blob:"7f8df272b92968d193741980376c969277aab207",reference_blob:"502296b81330c12f25c8f73930865018dbff3468",profiles:{N:{states:S.size,edges:N.edges.length},T:{states:S.size,edges:T.edges.length}},evaluations:results,booleanTruthTable:boolean,assertionCounts:checks,totalAssertions:Object.values(checks).reduce((a,b)=>a+b,0),scope:"Declared CTL fragment and six exact LTL formulas; fair LTL-02/03 only. No native checker execution."},certificates,witnesses};
}
const fs=require("fs"),crypto=require("crypto"),path=require("path");
const read=(name,pin)=>{const b=fs.readFileSync(path.join(__dirname,name));const h=crypto.createHash("sha1").update("blob "+b.length+"\0").update(b).digest("hex");if(h!==pin)throw Error("input identity mismatch "+name);return JSON.parse(b);};
const result=temporal(read("g024a-temporal-contract.json","7f8df272b92968d193741980376c969277aab207"),read("historical-strict-dangling-reference-relation.json","502296b81330c12f25c8f73930865018dbff3468"));
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(result,null,2)+"\n");else console.log(JSON.stringify(result.summary,null,2));
