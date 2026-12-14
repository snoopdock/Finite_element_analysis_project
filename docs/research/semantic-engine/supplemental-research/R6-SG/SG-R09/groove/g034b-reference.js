#!/usr/bin/env node
"use strict";
// G03.4b reference engine; standard library only. Exact pinned input bytes required.
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
function derive(m,files){
 const need=(ok,msg)=>{if(!ok)throw Error(msg)}, rows=p=>files[p].trimEnd().split("\n").map(l=>l.split("\t")), S=rows("modern-reachable-states.tsv").map(r=>r[0]).sort(), n=S.length, I=new Map(S.map((s,i)=>[s,i])), initial=I.get(m.baseline.initial), all=()=>new Set(S.map((_,i)=>i)), empty=()=>new Set(), eq=(x,y)=>x.size===y.size&&[...x].every(i=>y.has(i)), not=x=>new Set([...all()].filter(i=>!x.has(i))), and=(x,y)=>new Set([...x].filter(i=>y.has(i))), or=(x,y)=>new Set([...x,...y]), arr=x=>[...x].sort((a,b)=>a-b), key=e=>JSON.stringify(e);
 need(n===1081&&I.size===n&&initial!==undefined,"carrier");
 const A=rows("modern-reachable-actions.tsv").map(([s,r,b,t])=>[s,r,b,t,"A"]), Q=rows("modern-reachable-properties.tsv").map(([s,r,t])=>[s,r,null,t,"Q"]), C=rows("modern-reachable-completion.tsv").map(([s,r,t])=>[s,r,null,t,"C_A"]), CN=m.completion.C_N.map(([s,r,t])=>[s,r,null,t,"C_N"]);
 const support=new Set(A.map(([s,r,b,t])=>[s,r,t].join("\t")));need(eq(support,new Set(rows("modern-reachable-support.tsv").map(r=>r.join("\t")))),"action support");need(new Set(A.map(key)).size===3816,"action uniqueness");
 function graph(edges){let out=S.map(()=>[]),adj=S.map(()=>new Set()),rev=S.map(()=>new Set());for(const e of edges){let s=I.get(e[0]),t=I.get(e[3]);need(s!==undefined&&t!==undefined,"endpoint");out[s].push(e);adj[s].add(t);rev[t].add(s)}return {out,adj:adj.map(x=>[...x]),rev:rev.map(x=>[...x]),edges}}
 const G={A_RAW:graph(A),N_RAW:graph([...A,...Q]),T:graph([...A,...C]),N_TOTAL:graph([...A,...Q,...CN])};
 const atom={hasLeader:new Set(),hasMsg:new Set(),twoLeaders:empty(),transformerDeadlock:empty(),nativeDeadlock:empty()};
 for(let i=0;i<n;i++){const [p,e,h]=S[i].split("|");if(e==="1")atom.hasLeader.add(i);if([...h].some(v=>v!=="0"))atom.hasMsg.add(i);if(!G.A_RAW.adj[i].length)atom.transformerDeadlock.add(i);if(!G.N_RAW.adj[i].length)atom.nativeDeadlock.add(i)}
 need(eq(new Set(Q.map(key)),new Set(["hasLeader","hasMsg","twoLeaders"].flatMap(r=>[...atom[r]].map(i=>key([S[i],r,null,S[i],"Q"]))))),"valuation");need(eq(new Set(C.map(e=>I.get(e[0]))),atom.transformerDeadlock)&&C.every(e=>e[0]===e[3]),"A completion");need(eq(new Set(CN.map(e=>I.get(e[0]))),atom.nativeDeadlock)&&CN.every(e=>e[0]===e[3]),"N completion");
 function bfs(g,start,goal,allowed=all()){if(!allowed.has(start))return null;const q=[start],parent=new Map([[start,null]]);for(let j=0;j<q.length;j++){let s=q[j];if(goal(s)){let p=[];while(parent.get(s)!==null){let e=parent.get(s);p.push(e);s=I.get(e[0])}return p.reverse()}for(const e of g.out[s]){const t=I.get(e[3]);if(allowed.has(t)&&!parent.has(t)){parent.set(t,e);q.push(t)}}}return null}
 for(const [p,g] of Object.entries(G)){const counts=m.profiles[p];need(g.adj.reduce((a,x)=>a+x.length,0)===counts.unlabelled_pairs&&g.adj.filter(x=>!x.length).length===counts.zero_outdegree,"profile census "+p);need(bfs(g,initial,()=>false)===null,"BFS sanity");const seen=new Set([initial]),q=[initial];for(let i=0;i<q.length;i++)for(const t of g.adj[q[i]])if(!seen.has(t)){seen.add(t);q.push(t)}need(seen.size===n,"reachability "+p)}
 // CTL algorithm 1: global round-wise fixed points.
 function ctl(f,g,mode){
  if(typeof f==="boolean")return f?all():empty();if(typeof f==="string"){need(atom[f],"unknown atom");return new Set(atom[f])}
  let [op,a,b]=f,x=ctl(a,g,mode),y=b===undefined?null:ctl(b,g,mode);
  const preE=z=>new Set(S.map((_,i)=>i).filter(i=>g.adj[i].some(j=>z.has(j)))),preA=z=>new Set(S.map((_,i)=>i).filter(i=>g.adj[i].every(j=>z.has(j)))), dead=new Set(S.map((_,i)=>i).filter(i=>!g.adj[i].length));
  function until(p,q,universal){
   if(mode===1){let z=new Set(q);for(let k=0;k<=n;k++){let next=or(q,and(p,universal?and(not(dead),preA(z)):preE(z)));if(eq(z,next))return z;z=next}throw Error("fixed point bound")}
   // CTL algorithm 2: reverse worklist with distinct-successor counters.
   let z=new Set(q),queue=[...q],remaining=g.adj.map(a=>a.length);
   for(let k=0;k<queue.length;k++)for(const i of g.rev[queue[k]]){remaining[i]--;if(!z.has(i)&&p.has(i)&&(!universal||remaining[i]===0)){z.add(i);queue.push(i)}}return z
  }
  if(op==="not")return not(x);if(op==="and")return and(x,y);if(op==="or")return or(x,y);
  if(op==="EX")return preE(x);if(op==="AX")return preA(x);
  if(op==="EU")return until(x,y,false);if(op==="AU")return until(x,y,true);
  if(op==="EF")return until(all(),x,false);if(op==="AF")return until(all(),x,true);
  if(op==="AG")return not(until(all(),not(x),false));
  if(op==="EG"){if(mode===1)return not(until(all(),not(x),true));let z=new Set(x);for(let k=0;k<=n;k++){let v=and(x,or(dead,preE(z)));if(eq(z,v))return z;z=v}throw Error("greatest bound")}
  throw Error("unsupported CTL "+op)
 }
 const formulas=new Map([...m.formulas,...m.deadlock_probes].map(f=>[f.id,f])), sets={}, ctlRows=[];
 // Exact state sets encoded by sorted state-index ranges, with deduplicated named sets.
 function intern(x){const v=arr(x),ranges=[];for(const i of v){let last=ranges.at(-1);if(last&&last[1]+1===i)last[1]=i;else ranges.push([i,i])}let name=Object.keys(sets).find(k=>JSON.stringify(sets[k])===JSON.stringify(ranges));if(!name){name="S"+String(Object.keys(sets).length+1).padStart(2,"0");sets[name]=ranges}return name}
 for(const c of [...m.cells,...m.deadlock_probe_cells]){const f=formulas.get(c.formula_id);if(f.logic!=="CTL")continue;const g=G[c.profile],x=ctl(f.ast,g,1),y=ctl(f.ast,g,2);need(eq(x,y),"CTL disagreement "+f.id+"/"+c.profile);ctlRows.push({id:f.id,profile:c.profile,initial:x.has(initial),count:x.size,set:intern(x)})}
 need(ctlRows.length===56,"CTL census");
 // Kosaraju with explicit stack; SCCs are on induced subset.
 function scc(g,allow){let seen=new Set(),order=[];for(const s of allow){if(seen.has(s))continue;seen.add(s);let stack=[[s,0]];while(stack.length){let f=stack.at(-1),adj=g.adj[f[0]];if(f[1]===adj.length){order.push(f[0]);stack.pop();continue}let t=adj[f[1]++];if(allow.has(t)&&!seen.has(t)){seen.add(t);stack.push([t,0])}}}seen.clear();let cs=[];for(const s of order.reverse()){if(seen.has(s))continue;let c=new Set([s]),q=[s];seen.add(s);for(let j=0;j<q.length;j++)for(const t of g.rev[q[j]])if(allow.has(t)&&!seen.has(t)){seen.add(t);c.add(t);q.push(t)}cs.push(c)}need(seen.size===allow.size,"SCC cover");return cs}
 const cyclic=(g,c)=>c.size>1||[...c].some(i=>g.adj[i].includes(i));
 function cycle(g,c,s){for(const e of g.out[s]){let t=I.get(e[3]);if(c.has(t)){let p=bfs(g,t,i=>i===s,c);if(p!==null)return [e,...p]}}throw Error("no cycle")}
 function extend(g,s){const cs=scc(g,all()).filter(c=>cyclic(g,c)),targets=new Set(cs.flatMap(c=>[...c]));const p=bfs(g,s,i=>targets.has(i));need(p!==null,"total extension");const t=p.length?I.get(p.at(-1)[3]):s,c=cs.find(c=>c.has(t));return {path:p,cycle:cycle(g,c,t)}}
 function lassoFrom(g,prefix){let t=prefix.length?I.get(prefix.at(-1)[3]):initial,ex=extend(g,t);return {prefix:[...prefix,...ex.path],cycle:ex.cycle}}
 // Generic LTL evaluator on exact finite lasso (independent of search).
 function checkLasso(g,w,f,fair=false){
  need(w&&w.cycle.length>0,"empty cycle");let cur=initial;const es=[...w.prefix,...w.cycle],vs=[];let startCycle;
  for(let i=0;i<es.length;i++){if(i===w.prefix.length)startCycle=cur;const e=es[i];need(I.get(e[0])===cur&&g.out[cur].some(v=>key(v)===key(e)),"witness occurrence/continuity");vs.push(cur);cur=I.get(e[3])}need(cur===startCycle,"cycle closure");
  const next=i=>i+1===es.length?w.prefix.length:i+1;
  function evalF(f){if(typeof f==="boolean")return vs.map(()=>f);if(typeof f==="string")return vs.map(i=>atom[f].has(i));let [op,a,b]=f,x=evalF(a),y=b===undefined?null:evalF(b);if(op==="not")return x.map(v=>!v);if(op==="or")return x.map((v,i)=>v||y[i]);if(op==="and")return x.map((v,i)=>v&&y[i]);if(op==="X")return x.map((_,i)=>x[next(i)]);if(op==="F"||op==="G"){let z=x.map(()=>op==="G");for(let k=0;k<=es.length;k++){let v=x.map((p,i)=>op==="F"?p||z[next(i)]:p&&z[next(i)]);if(v.every((p,i)=>p===z[i]))return v;z=v}throw Error("lasso fixed point")}throw Error("LTL operator")}
  let justice=null;if(fair){justice=classes.map(c=>({id:c.id,disabled:vs.slice(w.prefix.length).some(i=>!enabled[c.id].has(i)),taken:w.cycle.some(e=>member(c,e))}));need(justice.every(j=>j.disabled||j.taken),"unfair witness")}
  return {value:evalF(f)[0],justice}
 }
 const classes=m.fairness.classes;
 function member(c,e){if(e[4]!=="A"||e[1]!==c.rule||e[0].split("|")[1]!==String(c.phase))return false;const b=e[2].split(",").map(Number);return c.rule==="create-msg"?b.length===1&&b[0]===1&&e[0].split("|")[2][0]==="0":b[0]===c.source_owner&&b[1]===c.message}
 const enabled=Object.fromEntries(classes.map(c=>[c.id,new Set(A.filter(e=>member(c,e)).map(e=>I.get(e[0])))]));
 // Independent fair SCC condition: generalized justice acceptance on a recurrent closed walk, not fairness of all edges.
 function fairComponents(g,allow){return scc(g,allow).filter(c=>cyclic(g,c)).map(c=>({c,justice:classes.map(a=>({id:a.id,disabled:[...c].some(i=>!enabled[a.id].has(i)),taken:[...c].some(i=>g.out[i].some(e=>c.has(I.get(e[3]))&&member(a,e)))}))}))}
 function fairWalk(g,item,s){let p=[],cur=s;for(const j of item.justice){const a=classes.find(c=>c.id===j.id);if(j.disabled){let v=bfs(g,cur,i=>!enabled[a.id].has(i),item.c);need(v!==null,"justice state");p.push(...v);if(v.length)cur=I.get(v.at(-1)[3])}else{let v=bfs(g,cur,i=>g.out[i].some(e=>item.c.has(I.get(e[3]))&&member(a,e)),item.c);need(v!==null,"justice edge");p.push(...v);if(v.length)cur=I.get(v.at(-1)[3]);let e=g.out[cur].find(e=>item.c.has(I.get(e[3]))&&member(a,e));p.push(e);cur=I.get(e[3])}}let back=bfs(g,cur,i=>i===s,item.c);need(back!==null,"fair closure");p.push(...back);return p.length?p:cycle(g,item.c,s)}
 const ltlRows=[],witnesses={},fairData={};
 const H=atom.hasLeader,M=atom.hasMsg,D=atom.transformerDeadlock,U=atom.twoLeaders, noH=not(H);
 // Independently search violations with graph paths and recurrent SCCs; cross-check ordinary LTL via equivalent CTL on total relations.
 const translations={"LTL-01":["AG",["not","twoLeaders"]],"LTL-02":["AF","hasLeader"],"LTL-03":["AG",["AF","hasLeader"]],"LTL-04":["AG",["or",["not","hasLeader"],["AG","hasLeader"]]],"LTL-05":["AG",["or",["or",["not","hasLeader"],"hasMsg"],["AX","hasMsg"]]],"LTL-06":["AG",["not","transformerDeadlock"]]};
 for(const c of m.cells){const f=formulas.get(c.formula_id);if(f.logic!=="LTL")continue;let fair=c.profile.startsWith("WF"),g=G[fair?m.profiles[c.profile].base:c.profile],id=f.id,w=null,method,positiveCertificate=null;
  if(id==="LTL-02"||id==="LTL-03"){
   const allow=noH, items=fair?fairComponents(g,allow):scc(g,allow).filter(x=>cyclic(g,x)).map(c=>({c,justice:[]})), good=items.filter(v=>v.justice.every(j=>j.disabled||j.taken)), reachableGood=[];
   for(const v of good){const p=bfs(g,initial,i=>v.c.has(i),id==="LTL-02"?allow:all());if(p!==null)reachableGood.push({v,p})}
   method=fair?"induced leader-free SCC with occurrence-class justice":"induced leader-free cyclic SCC";
   positiveCertificate={cyclic_components:items.length,accepting_reachable:reachableGood.length};
   if(reachableGood.length){const {v,p}=reachableGood[0],s=p.length?I.get(p.at(-1)[3]):initial;w={prefix:p,cycle:fair?fairWalk(g,v,s):cycle(g,v.c,s)}}
   if(fair){fairData[c.profile]={leader_free_components:items.map(v=>({set:intern(v.c),size:v.c.size,justice:v.justice})),enabled_counts:Object.fromEntries(classes.map(a=>[a.id,enabled[a.id].size]))};
    // Independent direct constructive certificate: reach empty without leader, then explicit completion.
    let p=bfs(g,initial,i=>S[i]==="-|0|0000",noH);need(p!==null,"empty fair prefix");let s=I.get("-|0|0000"),e=g.out[s].find(e=>e[4].startsWith("C_")&&e[0]===e[3]);need(e,"empty completion");const alt={prefix:p,cycle:[e]};need(checkLasso(g,alt,f.ast,true).value===false&&w!==null,"fair cross-check");w=alt;
   }
  }else if(id==="LTL-01"||id==="LTL-06"){const bad=id==="LTL-01"?U:D,p=bfs(g,initial,i=>bad.has(i));method="reachable bad-state search";positiveCertificate={bad_states:bad.size};if(p!==null)w=lassoFrom(g,p)}
  else if(id==="LTL-04"){method="reachable leader-to-nonleader path search";let lost=0;outer:for(const s of H){let p=bfs(g,s,i=>!H.has(i));if(p!==null){lost++;w=lassoFrom(g,[...bfs(g,initial,i=>i===s),...p]);break outer}}positiveCertificate={leader_states_checked:w?null:H.size,loss_found:lost>0}}
  else if(id==="LTL-05"){method="reachable violating next-edge search";let bad=g.edges.filter(e=>H.has(I.get(e[0]))&&!M.has(I.get(e[0]))&&!M.has(I.get(e[3])));positiveCertificate={violating_occurrences:bad.length};if(bad.length){let e=bad[0];w=lassoFrom(g,[...bfs(g,initial,i=>i===I.get(e[0])),e])}}
  else throw Error("unsupported LTL");
  let value=w===null;if(!fair)need(ctl(translations[id],g,2).has(initial)===value,"LTL/CTL cross-check "+id+"/"+c.profile);
  const k=id+"|"+c.profile;if(w){const chk=checkLasso(g,w,f.ast,fair);need(chk.value===false,"not counterexample "+k);witnesses[k]={...w,justice:chk.justice}}
  ltlRows.push({id,profile:c.profile,initial:value,method,certificate:positiveCertificate,witness:w?k:null})
 }
 need(ltlRows.length===16,"LTL census");
 // Fair nonvacuity, including a post-election completion/cycle, separately from counterexamples.
 for(const p of ["WF1_CLASS_T","WF1_CLASS_N_TOTAL"]){const g=G[m.profiles[p].base],items=fairComponents(g,H).filter(v=>v.justice.every(j=>j.disabled||j.taken));let item=items[0];need(item,"elected fair SCC");const path=bfs(g,initial,i=>item.c.has(i));need(path!==null,"fair elected reach");let s=path.length?I.get(path.at(-1)[3]):initial;let w={prefix:path,cycle:fairWalk(g,item,s)};let chk=checkLasso(g,w,["F","hasLeader"],true);need(chk.value,"elected fair witness");fairData[p].elected_nonvacuity={...w,justice:chk.justice}}
 const boolRows=m.boolean_controls.map(c=>{let [p,op,q]=c.raw.split(" ");p=p==="true";q=q==="true";let std=op==="->"?!p||q:op==="<-"?!q||p:p===q;need(std===c.standard&&std===c.source_prediction_safe,"Boolean contract");return {id:c.id,standard:std,raw_source_prediction:c.source_prediction_raw,safe_source_prediction:c.source_prediction_safe,native:"NOT_EXECUTED"}});
 const cert={schema:"G03.4b-reference-certificates-v1",state_order:S,sets,ctl:ctlRows,ltl:ltlRows,witnesses,fairness:fairData,boolean:boolRows};
 // Certificate cross-check, including exact sets and witnessed path semantics; fail closed on missing/changed fields.
 function verify(c){need(JSON.stringify(c.state_order)===JSON.stringify(S),"state order");need(c.ctl.length===56&&c.ltl.length===16,"cell coverage");need(new Set(c.ctl.map(r=>r.id+"|"+r.profile)).size===56&&new Set(c.ltl.map(r=>r.id+"|"+r.profile)).size===16,"duplicate cells");for(const r of c.ctl){let f=formulas.get(r.id),g=G[r.profile];need(f&&f.logic==="CTL"&&g&&c.sets[r.set],"CTL identity");let x=new Set();let last=-1;for(const [a,b] of c.sets[r.set]){need(Number.isInteger(a)&&Number.isInteger(b)&&a>last&&a<=b&&b<n,"invalid ranges");for(let i=a;i<=b;i++)x.add(i);last=b}need(x.size===r.count&&x.has(initial)===r.initial&&eq(x,ctl(f.ast,g,2)),"CTL set mismatch")}
  for(const r of c.ltl){let k=r.id+"|"+r.profile,orig=ltlRows.find(x=>x.id+"|"+x.profile===k);need(orig&&r.initial===orig.initial&&JSON.stringify(r.certificate)===JSON.stringify(orig.certificate),"LTL verdict/certificate");if(!r.initial){need(r.witness===k&&c.witnesses[k],"missing lasso");let fair=r.profile.startsWith("WF"),g=G[fair?m.profiles[r.profile].base:r.profile];let chk=checkLasso(g,c.witnesses[k],formulas.get(r.id).ast,fair);need(!chk.value&&JSON.stringify(chk.justice)===JSON.stringify(c.witnesses[k].justice),"lasso verdict/justice")}else need(r.witness===null,"positive witness field")}
  need(Object.keys(c.witnesses).length===ltlRows.filter(r=>!r.initial).length,"extraneous lasso");
  for(const p of Object.keys(fairData)){let g=G[m.profiles[p].base],w=c.fairness[p].elected_nonvacuity,chk=checkLasso(g,w,["F","hasLeader"],true);need(chk.value&&JSON.stringify(chk.justice)===JSON.stringify(w.justice),"fair nonvacuity");need(JSON.stringify(c.fairness[p].leader_free_components)===JSON.stringify(fairData[p].leader_free_components)&&JSON.stringify(c.fairness[p].enabled_counts)===JSON.stringify(fairData[p].enabled_counts),"fair SCC certificate")}
  need(JSON.stringify(c.boolean)===JSON.stringify(boolRows),"Boolean controls")
 }
 verify(cert);
 const mutations=[["missing CTL cell",c=>c.ctl.pop()],["duplicate CTL cell",c=>c.ctl[1]=c.ctl[0]],["wrong satisfaction set",c=>{c.ctl[0].set=c.ctl.find(x=>x.count===0).set}],["wrong initial verdict",c=>c.ctl[0].initial=!c.ctl[0].initial],["missing LTL witness",c=>delete c.witnesses[Object.keys(c.witnesses)[0]]],["broken cycle",c=>c.witnesses[Object.keys(c.witnesses)[0]].cycle=[]],["fabricated occurrence",c=>{c.witnesses[Object.keys(c.witnesses)[0]].cycle[0][2]="999"}],["changed fair justice",c=>{let k=Object.keys(c.witnesses).find(x=>x.includes("WF1"));c.witnesses[k].justice[0].disabled=false;c.witnesses[k].justice[0].taken=false}],["wrong fair verdict",c=>c.ltl.find(x=>x.profile.startsWith("WF")).initial=true],["premature Boolean native verdict",c=>c.boolean[0].native="PASS"]];
 const controls=[];for(const [name,mut] of mutations){let c=JSON.parse(JSON.stringify(cert));mut(c);let why=null;try{verify(c)}catch(e){why=String(e.message||e)}need(why,"mutation accepted "+name);controls.push({name,rejected:true,reason:why})}
 const summary={status:"PASS_SCOPED_MODERN_TEMPORAL_REFERENCE",counts:{primary:48,ctl_primary:32,ctl_probes:24,ltl_ordinary:12,ltl_fair:4,boolean_standard_pairs:12,unique_state_sets:Object.keys(sets).length,negative_ltl_witnesses:Object.keys(witnesses).length,corruption_controls:controls.length},ctl:ctlRows,ltl:ltlRows,boolean:boolRows,controls,scope:"V8 execution on pinned reference data; exact CTL round/worklist comparison; ordinary LTL fragment graph-search vs CTL translations; fairness SCC vs explicit empty-state lassos; no native temporal execution."};
 return {summary,cert}
}
module.exports={derive};
if(require.main===module){const dir=process.argv[2]||__dirname;const blob=b=>crypto.createHash("sha1").update("blob "+b.length+"\0").update(b).digest("hex");const read=(name,pin)=>{const b=fs.readFileSync(path.join(dir,name));if(blob(b)!==pin)throw Error("input pin "+name);return b.toString("utf8")};const m=JSON.parse(read("g034a-temporal-contract.json","277b6d43dc660fb46e1abfe83c5d3b787f5fc392"));const files=Object.fromEntries(Object.entries(m.baseline.inputs).map(([p,h])=>[p,read(p,h)]));const result=derive(m,files);process.stdout.write(JSON.stringify(result,null,2)+"\n")}
