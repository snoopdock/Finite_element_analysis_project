'use strict';
// G04.5 finite reference temporal and lasso checks; not native product verification.
const pins={
  "g044-reference-closure-and-property-receipt.json": "f9916b4b82304d423c3d6229b98dabae8e8d45ae",
  "g024e-capability-boundary.json": "d8467411939e297d3ebbc0a7f68e5829686af09d",
  "g034e-capability-boundary.json": "ddacaf65383460d7367e6b289cb6f3335e4bb26a",
  "g034a-temporal-contract.json": "277b6d43dc660fb46e1abfe83c5d3b787f5fc392",
  "g034b-reference-certificates.json": "ba155ce4f592ae75b1a167a000091401002002be",
  "g024b-temporal-certificates.json": "a33635615f95fd853f50b7ea0e41409914c9783f",
  "g024b-temporal-witnesses.json": "399ccdad3ea773829b3a7585b1447846cdc091e6",
  "modern-reachable-states.tsv": "f4d9b4a7326cc3d37a65a855233656d8bd11fa90",
  "modern-reachable-actions.tsv": "91f74937e9d296bde24142bdc0868f638d967ad7",
  "modern-reachable-properties.tsv": "930ff557f5e2dbb4035be7659214ddf70f14e634",
  "modern-reachable-completion.tsv": "7d362ef862ce3152d97277021307be348a9f6919",
  "historical-strict-dangling-reference-relation.json": "502296b81330c12f25c8f73930865018dbff3468"
};
function need(x,m){if(!x)throw Error(m)}
const key=JSON.stringify;
function equal(a,b){return key([...a].map(key).sort())===key([...b].map(key).sort())}
function makeModel(d,version,profile){
 const rows=n=>d[n].trimEnd().split("\n").map(x=>x.split("\t")),hist=version==="historical";
 let S,A,Q,root,vals=new Map(),rank=new Map();
 if(hist){const h=JSON.parse(d["historical-strict-dangling-reference-relation.json"]);S=h.states.map(x=>x.key);A=h.arcs.map(x=>[x.source,x.rule,x.message,x.target,"A"]);Q=h.states.flatMap(x=>Object.entries(x.properties).filter(([_,v])=>v).map(([p])=>[x.key,p,null,x.key,"Q"]));root="0,0,0,0,0";for(const x of h.states)vals.set(x.key,{...x.properties});}
 else{const s=rows("modern-reachable-states.tsv");S=s.map(x=>x[0]);A=rows("modern-reachable-actions.tsv").map(x=>[...x,"A"]);Q=rows("modern-reachable-properties.tsv").map(([s,r,t])=>[s,r,null,t,"Q"]);root="1234|0|0000";for(const x of s){vals.set(x[0],{hasLeader:+x[1]>0,hasMsg:+x[2]>0,twoLeaders:+x[3]>0});rank.set(x[0],+x[4]);}}
 const aSrc=new Set(A.map(e=>e[0])),nSrc=new Set([...A,...Q].map(e=>e[0]));
 const CA=S.filter(s=>!aSrc.has(s)).map(s=>[s,hist?"@completion":"deadlock-completion",null,s,"C_A"]),CN=S.filter(s=>!nSrc.has(s)).map(s=>[s,"native-deadlock-completion",null,s,"C_N"]);
 if(!hist)need(equal(CA.map(([s,r,b,t])=>[s,r,t]),rows("modern-reachable-completion.tsv")),"completion correspondence");
 for(const s of S)Object.assign(vals.get(s),{transformerDeadlock:!aSrc.has(s),nativeDeadlock:!nSrc.has(s)});
 const base=profile.replace(/^WF1_CLASS_/,"").replace(/^WF1_/,"");need((hist?["N","T"]:["A_RAW","N_RAW","T","N_TOTAL"]).includes(base),"profile identity");
 const E=base==="T"?[...A,...CA]:base==="N_TOTAL"?[...A,...Q,...CN]:base==="N"||base==="N_RAW"?[...A,...Q]:A;
 const out=new Map(S.map(s=>[s,[]])),raw=new Map(S.map(s=>[s,[]]));for(const e of E)out.get(e[0]).push(e);for(const e of A)raw.get(e[0]).push(e);
 return {version,profile,base,S,A,E,vals,root,out,raw,rank};
}
function ctl(m,ast){
 const S=m.S,out=new Map(S.map(s=>[s,[...new Set(m.out.get(s).map(e=>e[3]))]])),memo=new Map();
 const not=X=>new Set(S.filter(s=>!X.has(s)));
 function solve(a){let k=key(a);if(memo.has(k))return memo.get(k);let r;
 if(typeof a==="boolean")r=new Set(a?S:[]);
 else if(typeof a==="string"){need(S.every(s=>typeof m.vals.get(s)[a]==="boolean"),"atom vocabulary");r=new Set(S.filter(s=>m.vals.get(s)[a]));}
 else{const [op,x,y]=a,X=solve(x);
 if(op==="not")r=not(X);
 else if(op==="or")r=new Set([...X,...solve(y)]);
 else if(op==="and"){const Y=solve(y);r=new Set([...X].filter(s=>Y.has(s)));}
 else if(op==="AX"||op==="EX")r=new Set(S.filter(s=>op==="AX"?out.get(s).every(t=>X.has(t)):out.get(s).some(t=>X.has(t))));
 else if(op==="AF"||op==="EF"){r=new Set(X);while(true){const next=new Set(r);for(const s of S){const o=out.get(s);if(op==="EF"?o.some(t=>r.has(t)):o.length>0&&o.every(t=>r.has(t)))next.add(s);}if(next.size===r.size)break;r=next;}}
 else if(op==="AG")r=not(solve(["EF",["not",x]]));
 else if(op==="EG")r=not(solve(["AF",["not",x]]));
 else throw Error("CTL fragment");}memo.set(k,r);return r;}return solve(ast);
}
function classOf(m,e){
 if(e[4]!=="A")return null;
 const [s,r,b]=e,phase=m.version==="historical"?s.split(",")[0]:s.split("|")[1];if(phase!=="0")return null;
 const v=m.version==="historical"?[null,b]:String(b).split(",").map(Number);
 if(r==="create-msg"&&(m.version==="historical"?b===1:v[0]===1))return "create1";
 if(v[1]!==1)return null;
 const owner=m.version==="historical"?Number(s.split(",")[1]):v[0];
 if(r==="forward"&&[1,2,3].includes(owner))return "forward1_at"+owner;
 if(r==="leader"&&owner===4)return "elect1_at4";return null;
}
function justice(m,cycle,expanded=null){
 return ["create1","forward1_at1","forward1_at2","forward1_at3","elect1_at4"].map(id=>({id,disabled:cycle.some(e=>(expanded===null||expanded.has(e[0]))&&!m.raw.get(e[0]).some(x=>classOf(m,x)===id)),taken:cycle.some(e=>classOf(m,e)===id)}));
}
function cyclicComponents(m,allowed){
 const set=new Set(allowed),seen=new Set(),order=[],rev=new Map(allowed.map(s=>[s,[]]));
 for(const s of allowed)for(const e of m.out.get(s))if(set.has(e[3]))rev.get(e[3]).push(s);
 function dfs(s){seen.add(s);for(const e of m.out.get(s))if(set.has(e[3])&&!seen.has(e[3]))dfs(e[3]);order.push(s)}
 for(const s of allowed)if(!seen.has(s))dfs(s);seen.clear();const result=[];
 for(const start of order.reverse()){if(seen.has(start))continue;const q=[start];seen.add(start);for(let i=0;i<q.length;i++)for(const t of rev.get(q[i]))if(!seen.has(t)){seen.add(t);q.push(t);}if(q.length>1||m.out.get(start).some(e=>e[3]===start))result.push(q);}return result;
}
function fairComponents(m){
 const comps=cyclicComponents(m,m.S.filter(s=>!m.vals.get(s).hasLeader)),accepted=[];
 for(const ss of comps){const set=new Set(ss),edges=ss.flatMap(s=>m.out.get(s).filter(e=>set.has(e[3])));if(justice(m,edges).every(x=>x.disabled||x.taken))accepted.push(ss);}
 return {cyclic_components:comps.length,fair_components:accepted.length,fair_states:accepted.reduce((n,x)=>n+x.length,0)};
}
function lasso(m,w,ast,requireFair=false,partial=null){
 const p=w.prefix,c=w.cycle;need(Array.isArray(p)&&Array.isArray(c)&&c.length>0,"nonempty lasso");
 const E=new Set((partial?partial.edges:m.E).map(key)),full=new Set(m.E.map(key));let at=m.root;
 for(const e of p){need(Array.isArray(e)&&e.length===5&&e[0]===at,"lasso connectivity");need(E.has(key(e))&&full.has(key(e)),"edge occurrence/role");at=e[3];}
 const entry=at;
 for(const e of c){need(Array.isArray(e)&&e.length===5&&e[0]===at,"lasso connectivity");need(E.has(key(e))&&full.has(key(e)),"edge occurrence/role");at=e[3];}
 need(at===entry,"cycle closure");
 if(partial)for(const e of [...p,...c])if(e[4]==="C_A"||e[4]==="C_N")need(partial.expanded.has(e[0]),"completion requires expansion");
 const seq=[...p,...c].map(e=>e[0]),n=seq.length,next=i=>i+1<n?i+1:p.length;
 function val(a){if(typeof a==="string"){need(seq.every(s=>typeof m.vals.get(s)[a]==="boolean"),"atom vocabulary");return seq.map(s=>m.vals.get(s)[a]);}
 const [op,x,y]=a,X=val(x);
 if(op==="not")return X.map(v=>!v);
 if(op==="or"||op==="and"){const Y=val(y);return X.map((v,i)=>op==="or"?v||Y[i]:v&&Y[i]);}
 if(op==="X")return X.map((v,i)=>X[next(i)]);
 if(op==="F"||op==="G"){let R=Array(n).fill(op==="G");while(true){const T=X.map((v,i)=>op==="G"?v&&R[next(i)]:v||R[next(i)]);if(key(T)===key(R))return T;R=T;}}
 throw Error("LTL fragment");}
 const truth=val(ast)[0],j=justice(m,c,partial?partial.expanded:null);if(requireFair)need(j.every(x=>x.disabled||x.taken),"fairness not established");return {truth,justice:j,prefix:p.length,cycle:c.length};
}
function ordinaryCTL(id){return {"LTL-01":["AG",["not","twoLeaders"]],"LTL-02":["AF","hasLeader"],"LTL-03":["AG",["AF","hasLeader"]],"LTL-04":["AG",["or",["not","hasLeader"],["AG","hasLeader"]]],"LTL-05":["AG",["or",["or",["not","hasLeader"],"hasMsg"],["AX","hasMsg"]]],"LTL-06":["AG",["not","transformerDeadlock"]]}[id];}
function historicalWitness(w){need(w,"missing witness");const f=e=>[e.source,e.rule,e.message,e.target,{transformer:"A",property:"Q",completion:"C_A"}[e.role]];return {prefix:w.prefix.map(f),cycle:w.cycle.map(f)};}
function partial(m,k){const expanded=new Set(m.S.filter(s=>m.rank.get(s)<k));return {expanded,edges:m.E.filter(e=>expanded.has(e[0]))};}
function calculate(d){
 const p=JSON.parse(d["g044-reference-closure-and-property-receipt.json"]);need(p.status==="PASS_SCOPED_REFERENCE_CLOSURE_AND_PROPERTY_CONTRACT"&&p.production===false&&p.authorizes_new_execution===false&&p.mdp_hold==="UNCHANGED","authority boundary");
 const mc=JSON.parse(d["g034e-capability-boundary.json"]),hc=JSON.parse(d["g024e-capability-boundary.json"]),spec=JSON.parse(d["g034a-temporal-contract.json"]),cert=JSON.parse(d["g034b-reference-certificates.json"]),hcert=JSON.parse(d["g024b-temporal-certificates.json"]),hw=JSON.parse(d["g024b-temporal-witnesses.json"]);
 need(mc.authorizes_new_execution===false&&mc.cells.length===48&&hc.records.length===32,"manifest boundary");
 const forms=new Map([...spec.formulas,...spec.deadlock_probes].map(x=>[x.id,x])),models=new Map(),get=(v,p)=>{const k=v+"/"+p;if(!models.has(k))models.set(k,makeModel(d,v,p));return models.get(k);};
 const results=[],witnesses=[],fair=[],diagnostics=[];
 for(const [v,records] of [["historical",hc.records],["modern",mc.cells]]){
 need(new Set(records.map(x=>x.id+"/"+x.profile)).size===records.length,"duplicate cell");
 for(const x of records){const m=get(v,x.profile),f=forms.get(x.id),expected=v==="historical"?x.verdict:x.reference.verdict;need(f&&f.text===x.formula&&f.logic===x.logic,"formula identity");let truth,count=null;
 if(x.logic==="CTL"){const S=ctl(m,f.ast);truth=S.has(m.root);count=S.size;const expectedSet=v==="historical"?hcert[x.id+"/"+x.profile].satisfying:cert.sets[x.reference.set].flatMap(([a,b])=>cert.state_order.slice(a,b+1));need(equal(S,expectedSet),"exact CTL satisfaction set");}
 else if(x.profile.startsWith("WF")){const z=fairComponents(m);truth=z.fair_components===0;fair.push({version:v,id:x.id,profile:x.profile,...z});const w=v==="historical"?historicalWitness(hw["fair-nonvacuity/"+m.base]):cert.fairness[x.profile].elected_nonvacuity;need(lasso(m,w,["F","hasLeader"],true).truth,"fair nonvacuity");}
 else{const ast=ordinaryCTL(x.id);need(ast,"LTL fragment");truth=ctl(m,ast).has(m.root);}
 need(truth===expected&&(x.logic!=="CTL"||count===(v==="historical"?x.satisfying_states:x.reference.count)),"reference verdict");const native=v==="historical"?x.qualification==="NATIVE_SCOPED":!!x.native;
 need(!x.profile.startsWith("WF")||!native,"native fairness promotion");results.push({version:v,id:x.id,profile:x.profile,truth,count,native_inherited:native});
 if(x.logic==="LTL"&&!truth){const w=v==="historical"?historicalWitness(hw[x.id+"/"+x.profile]):cert.witnesses[x.id+"|"+x.profile];need(w,"missing witness");const a=lasso(m,w,f.ast,x.profile.startsWith("WF"));need(!a.truth,"nonviolating lasso");witnesses.push({version:v,id:x.id,profile:x.profile,...a});}
 }}
 for(const x of cert.ctl.filter(x=>x.id.startsWith("DX"))){const m=get("modern",x.profile),S=ctl(m,forms.get(x.id).ast);need(equal(S,cert.sets[x.set].flatMap(([a,b])=>cert.state_order.slice(a,b+1)))&&S.size===x.count&&S.has(m.root)===x.initial,"deadlock probe set");diagnostics.push({id:x.id,profile:x.profile,count:S.size,initial:S.has(m.root)});}
 need(results.length===80&&diagnostics.length===24&&witnesses.length===19,"evidence denominator");
 const m=get("modern","T"),f=get("modern","WF1_CLASS_T"),ordinary=cert.witnesses["LTL-02|T"],fw=cert.witnesses["LTL-02|WF1_CLASS_T"],ast=forms.get("LTL-02").ast;
 const minDepth=(model,w)=>Math.max(...[...w.prefix,...w.cycle].map(e=>model.rank.get(e[0])))+1,k=minDepth(m,ordinary),kf=minDepth(f,fw);
 need(!lasso(m,ordinary,ast,false,partial(m,k)).truth&&!lasso(f,fw,ast,true,partial(f,kf)).truth,"partial counterexample");
 const actualJ=justice(m,ordinary.cycle),observedOnly={...m,raw:new Map(m.S.map(s=>[s,ordinary.cycle.filter(e=>e[0]===s)]))},naive=justice(observedOnly,ordinary.cycle);
 need(actualJ.some(x=>!x.disabled&&!x.taken)&&naive.every(x=>x.disabled||x.taken),"fairness omission discriminator");
 const profileDeltas=[];for(const id of spec.formulas.filter(x=>x.logic==="CTL").map(x=>x.id)){const a=ctl(get("modern","A_RAW"),forms.get(id).ast),b=ctl(get("modern","T"),forms.get(id).ast),n=ctl(get("modern","N_RAW"),forms.get(id).ast),t=ctl(get("modern","N_TOTAL"),forms.get(id).ast),diff=(x,y)=>[...new Set([...x,...y])].filter(s=>x.has(s)!==y.has(s)).sort();profileDeltas.push({id,raw_to_T:diff(a,b),N_raw_to_total:diff(n,t),T_to_N_total:diff(b,t)});}
 return {results,diagnostics,witnesses,fair,partial:{ordinary:{min_expansion_boundary:k,witness:ordinary},fair:{min_expansion_boundary:kf,witness:fw},fairness_omission:{actual:actualJ,cycle_only_naive:naive}},profileDeltas,authority:{production:false,authorizes_new_execution:false,mdp_hold:"UNCHANGED"}};
}
function exercise(d,r){
 const cert=JSON.parse(d["g034b-reference-certificates.json"]),m=makeModel(d,"modern","T"),f=makeModel(d,"modern","WF1_CLASS_T"),w=cert.witnesses["LTL-02|T"],fw=cert.witnesses["LTL-02|WF1_CLASS_T"],ast=["F","hasLeader"],copy=x=>JSON.parse(key(x)),tests=[];
 function reject(name,expected,fn){let actual="NOT_REJECTED";try{fn()}catch(e){actual=e.message}need(actual===expected,name+": "+actual);tests.push({name,expected,actual,rejected:true});}
 reject("empty cycle","nonempty lasso",()=>lasso(m,{...w,cycle:[]},ast));
 reject("wrong binding","edge occurrence/role",()=>{const x=copy(w);x.cycle[0][2]="1";lasso(m,x,ast)});
 reject("wrong role","edge occurrence/role",()=>{const x=copy(w);x.cycle[0][4]="Q";lasso(m,x,ast)});
 reject("disconnected path","lasso connectivity",()=>{const x=copy(w);x.cycle.reverse();lasso(m,x,ast)});
 reject("unclosed cycle","cycle closure",()=>{const x=copy(w);x.cycle.pop();lasso(m,x,ast)});
 reject("ordinary cycle promoted to fair","fairness not established",()=>lasso(f,w,ast,true));
 reject("foreign completion profile","edge occurrence/role",()=>{const x=copy(fw);x.cycle[0][1]="native-deadlock-completion";x.cycle[0][4]="C_N";lasso(f,x,ast,true)});
 reject("completion at unexpanded frontier","completion requires expansion",()=>{const p=partial(f,4);p.edges.push(...fw.cycle);lasso(f,fw,ast,true,p)});
 reject("not all witness edges recorded","edge occurrence/role",()=>lasso(m,w,ast,false,partial(m,r.partial.ordinary.min_expansion_boundary-1)));
 reject("unsupported formula atom","atom vocabulary",()=>lasso(m,w,["G","invented"]));
 const q=makeModel(d,"modern","WF1_CLASS_N_TOTAL"),elected=cert.fairness.WF1_CLASS_N_TOTAL.elected_nonvacuity;
 reject("no certified disabled evidence on observation cycle","fairness not established",()=>lasso(q,elected,ast,true,{edges:q.E,expanded:new Set()}));
 reject("native fairness escalation","native fairness promotion",()=>{const n="g034e-capability-boundary.json",x=JSON.parse(d[n]);x.cells.find(v=>v.profile.startsWith("WF")).native={route:"invented"};calculate({...d,[n]:key(x)})});
 reject("CTL set substitution","exact CTL satisfaction set",()=>{const n="g034e-capability-boundary.json",x=JSON.parse(d[n]);x.cells[0].reference.set="S02";calculate({...d,[n]:key(x)})});
 reject("MDP hold escalation","authority boundary",()=>{const n="g044-reference-closure-and-property-receipt.json",x=JSON.parse(d[n]);x.mdp_hold="RESUMED";calculate({...d,[n]:key(x)})});
 return tests;
}
if(require.main===module){const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),d={};for(const [n,p] of Object.entries(pins)){const b=fs.readFileSync(path.join(__dirname,n));if(crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')!==p)throw Error('pin '+n);d[n]=b.toString('utf8');}const result=calculate(d);console.log(JSON.stringify({result,tests:exercise(d,result)},null,2));}
module.exports={makeModel,ctl,lasso,justice,calculate,exercise};
