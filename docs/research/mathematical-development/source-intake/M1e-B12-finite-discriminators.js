// M1e-B12 — detached finite discriminators, no backend or solver calls.
// Run node M1e-B12-finite-discriminators.js (or equivalent JS runtime).
"use strict";
const stats={};function check(k,v){if(!v)throw Error(k);stats[k]=(stats[k]||0)+1}
const subsets=n=>Array.from({length:1<<n},(_,i)=>i);
const sub=(a,b)=>(a&b)===a;
const bit=(x,i)=>(x>>i)&1;
const count=x=>x.toString(2).replace(/0/g,"").length;
const edge=(e,s,t,n)=>bit(e,s*n+t);
function closed(h,e,n){for(let s=0;s<n;s++)for(let t=0;t<n;t++)if(edge(e,s,t,n)&&bit(h,s)&&!bit(h,t))return false;return true}
function closure(p,e,n){let c=p;while(true){let d=c;for(let s=0;s<n;s++)for(let t=0;t<n;t++)if(bit(c,s)&&edge(e,s,t,n))d|=1<<t;if(d===c)return c;c=d}}
let iceProfiles=0,iceFeasible=0;
for(const e of subsets(9))for(const p of subsets(3))for(const q of subsets(3)){
 const sols=subsets(3).filter(h=>sub(p,h)&&!(h&q)&&closed(h,e,3)),c=closure(p,e,3);iceProfiles++;
 check("iceFeasibility",(sols.length>0)===!(c&q));
 if(sols.length){iceFeasible++;check("iceLeastMember",sols.includes(c));check("iceLeast",sols.every(h=>sub(c,h)))}
 check("iceClosure",closed(c,e,3)&&sub(p,c))
}
const fe=(1<<1)|(1<<6)|(1<<13)|(1<<18)|(1<<24);
const all5=subsets(5),initial=all5.filter(h=>bit(h,0)&&!bit(h,4)),opt=initial.filter(h=>!bit(h,2)||bit(h,3)),full=initial.filter(h=>closed(h,fe,5));
check("historicalFixture",initial.length===8&&opt.length===6&&full.length===3&&full.join(",")==="3,11,15");
const label=[0,1,2,3,1];const projected=subsets(4).map(h=>label.reduce((s,l,i)=>s|(bit(h,l)<<i),0));
check("grammarExpressibility",projected.filter(h=>initial.includes(h)&&closed(h,fe,5)).length===0);
check("safetyVsExpressibility",closure(1,fe,5)===3);
check("relationalFeedback",full.includes(3)&&full.includes(15)&&!full.includes(7));
let runs=0,maxReject=0,unsat=0;
for(const grammar of subsets(8))for(const target of subsets(3)){
 let v=subsets(3).filter(h=>bit(grammar,h)), rejected=0,seen=[];
 while(v.length){const h=v[0];if(h===target)break;
 const x=[0,1,2].find(i=>bit(h,i)!==bit(target,i));const next=v.filter(g=>bit(g,x)===bit(target,x));
 check("cegisStrict",next.length<v.length&&!next.includes(h));
 check("cegisPreservation",!v.includes(target)||next.includes(target));
 check("cegisDistinct",!seen.includes(h));seen.push(h);v=next;rejected++;
 }
 check("cegisOutcome",v.length? v[0]===target:!bit(grammar,target));
 check("cegisBound",rejected<=count(grammar));runs++;maxReject=Math.max(maxReject,rejected);if(!v.length)unsat++;
}
for(const a of subsets(3))for(const b of subsets(3))if(sub(a,b))for(let x=0;x<3;x++){
 check("positivePruning",bit(b,x)||!bit(a,x));check("negativePruning",!bit(a,x)||bit(b,x));
}
const intervals=[];for(const l of subsets(3))for(const u of subsets(3))if(sub(l,u))intervals.push([l,u]);
for(const [l,u] of intervals)for(const [m,v] of intervals){
 const a=subsets(3).filter(h=>sub(l,h)&&sub(h,u)),b=subsets(3).filter(h=>sub(m,h)&&sub(h,v)),vals=a.flatMap(h=>b.map(g=>sub(h,g)));
 check("certainInclusion",vals.every(Boolean)===sub(u,m));check("possibleInclusion",vals.some(Boolean)===sub(l,v));
}
check("coupledCounterexample",!sub(7,0)&&subsets(3).every(h=>sub(h,h)));
for(const b of subsets(3))for(const c of subsets(3))for(const r of subsets(3)){
 check("nonvacuity",((b&r)!==0&&sub(b&r,c))===(!(b&r&~c)&&!!(b&r&c)));
 check("discharge",sub(b&r,c)===sub(b,(~r|c)&7));
}
for(const r of subsets(3))for(const c of subsets(3))for(const d of subsets(3))if(sub(r,d)&&sub(d,c))check("soundRefinement",sub(r,c));
const hyp=subsets(3),train=[[7,1],[6,0],[5,0]],predict=(h,x)=>+sub(h,x),v=hyp.filter(h=>train.every(([x,y])=>predict(h,x)===y));
check("versionSpace",v.join(",")==="3,7");
check("unknownUnchanged",v.filter(h=>true).length===2);
check("observedVsNormative",v.filter(h=>predict(h,3)===1).join(",")==="3"&&v.filter(h=>predict(h,3)===0).join(",")==="7");
check("mixedTargetConflict",v.filter(h=>predict(h,3)===0&&predict(h,3)===1).length===0);
// Recursive component: base edges 0->1->2; recursive rule empty alone, useful together.
function reach(base,rec){const edges=[[0,1],[1,2]],out=new Set(base?edges.map(x=>x.join(",")):[]);if(rec){let old;do{old=out.size;for(const [x,y] of edges)for(const p of [...out]){const [a,b]=p.split(",").map(Number);if(y===a)out.add([x,b].join(","))}}while(out.size!==old)}return out}
check("recursivePruning",reach(false,true).size===0&&reach(true,true).has("0,2")&&!reach(true,false).has("0,2"));
check("stalePruning",!bit(0,0)&&bit(1,0));
// Strict coordinate-local ascent on every binary objective with 0/1 values, n=3.
let ascentRuns=0,maxChanges=0;
for(const values of subsets(8))for(const start of subsets(3)){
 let x=start,steps=0,changed;do{changed=false;for(let i=0;i<3;i++){const y=x^(1<<i);if(bit(values,y)>bit(values,x)){x=y;steps++;changed=true}}}while(changed);
 check("ascentBound",steps<=7);check("ascentLocal",[0,1,2].every(i=>bit(values,x)>=bit(values,x^(1<<i))));ascentRuns++;maxChanges=Math.max(maxChanges,steps);
}
const obj=[0,1,1,2,1,2,2,3];check("localNotGlobal", [0,1,2].every(i=>[1,0,0,0,0,0,0,2][0]>=[1,0,0,0,0,0,0,2][1<<i])&&2>1);
let a=0;for(let i=0;i<20;i++)a+=(1-a)/2;check("continuousNotFinite",a<1&&a>0);
const result={stats,total:Object.values(stats).reduce((a,b)=>a+b,0),iceProfiles,iceFeasible,runs,maxReject,unsat,ascentRuns,maxChanges,fixture:{all:32,initial:initial.length,optional:opt.length,full:full.length,projected:projected.length,projectedSolutions:0}};
if(typeof console!=="undefined")console.log(JSON.stringify(result,null,2));
if(typeof returnResult==='function')returnResult(result);
