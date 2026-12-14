#!/usr/bin/env node
"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
function verifyFairReadback(d){
 const need=(x,msg)=>{if(!x)throw Error(msg)};
 const m=JSON.parse(d["g034a-temporal-contract.json"].content),c=JSON.parse(d["g034b-reference-certificates.json"].content),s=JSON.parse(d["g034b-reference-summary.json"].content),S=c.state_order,idx=new Map(S.map((k,i)=>[k,i]));
 const rows=p=>d[p].content.trimEnd().split("\n").map(l=>l.split("\t"));
 const A=rows("modern-reachable-actions.tsv").map(([u,r,b,v])=>[u,r,b,v,"A"]),Q=rows("modern-reachable-properties.tsv").map(([u,r,v])=>[u,r,null,v,"Q"]),C=rows("modern-reachable-completion.tsv").map(([u,r,v])=>[u,r,null,v,"C_A"]),CN=m.completion.C_N.map(([u,r,v])=>[u,r,null,v,"C_N"]);
 const noH=new Set(S.filter(k=>k.split("|")[1]==="0"));
 const cls=m.fairness.classes;
 function matches(a,e){if(e[4]!=="A"||e[1]!==a.rule||e[0].split("|")[1]!=="0")return false;const b=e[2].split(",").map(Number);return a.id==="create1"?b.length===1&&b[0]===1&&e[0].split("|")[2][0]==="0":b[0]===a.source_owner&&b[1]===a.message}
 const enabled=new Map(cls.map(a=>[a.id,new Set(A.filter(e=>matches(a,e)).map(e=>e[0]))]));
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const res={};
 for(const [p,edges] of [["WF1_CLASS_T",[...A,...C]],["WF1_CLASS_N_TOTAL",[...A,...Q,...CN]]]){
  const out=new Map([...noH].map(k=>[k,[]]));
  for(const e of edges)if(noH.has(e[0])&&noH.has(e[3]))out.get(e[0]).push(e);
  // Independent mutual-reachability partition, without Kosaraju/DFS finishing order.
  const reaches=new Map();for(const u of noH){let v=new Set([u]),queue=[u];for(let j=0;j<queue.length;j++)for(const e of out.get(queue[j]))if(!v.has(e[3])){v.add(e[3]);queue.push(e[3])}reaches.set(u,v)}
  let remain=new Set(noH),actual=[],nFair=0;
  while(remain.size){const u=remain.values().next().value,comp=[...reaches.get(u)].filter(v=>reaches.get(v).has(u)).sort();for(const v of comp)need(remain.delete(v),"partition overlap");if(comp.length===1&&!out.get(u).some(e=>e[3]===u))continue;const domain=new Set(comp),justice=cls.map(a=>({id:a.id,disabled:comp.some(v=>!enabled.get(a.id).has(v)),taken:comp.some(v=>out.get(v).some(e=>domain.has(e[3])&&matches(a,e)))}));if(justice.every(x=>x.disabled||x.taken))nFair++;actual.push({keys:comp,justice})}
  const stored=c.fairness[p].leader_free_components.map(x=>({keys:c.sets[x.set].flatMap(([a,b])=>S.slice(a,b+1)),justice:x.justice}));
  const sort=a=>a.sort((x,y)=>x.keys.join().localeCompare(y.keys.join()));
  need(eq(sort(actual),sort(stored)),"SCC exact component/justice mismatch "+p);
  need(eq(Object.fromEntries(cls.map(a=>[a.id,enabled.get(a.id).size])),c.fairness[p].enabled_counts),"enabled counts "+p);
  const w=c.witnesses["LTL-02|"+p], w3=c.witnesses["LTL-03|"+p];need(eq(w,w3),"fair liveness shared lasso");
  for(const w0 of [w,c.fairness[p].elected_nonvacuity]){let cur=m.baseline.initial,cycleStart;const all=[...w0.prefix,...w0.cycle];for(let j=0;j<all.length;j++){if(j===w0.prefix.length)cycleStart=cur;const e=all[j];need(e[0]===cur&&edges.some(f=>eq(f,e)),"witness edge membership");cur=e[3]}need(w0.cycle.length>0&&cur===cycleStart,"cycle closure");const justice=cls.map(a=>({id:a.id,disabled:w0.cycle.some(e=>!enabled.get(a.id).has(e[0])),taken:w0.cycle.some(e=>matches(a,e))}));need(eq(justice,w0.justice)&&justice.every(x=>x.disabled||x.taken),"justice witness")}
  need(w.prefix.every(e=>noH.has(e[0])&&noH.has(e[3]))&&w.cycle.every(e=>noH.has(e[0])&&noH.has(e[3])),"leader-free fair witness");
  need(c.fairness[p].elected_nonvacuity.cycle.every(e=>!noH.has(e[0])&&!noH.has(e[3])),"elected fair nonvacuity");
  res[p]={leader_free_states:noH.size,cyclic_components:actual.length,justice_accepting:nFair,justice_rejecting:actual.length-nFair,exact_component_and_justice_match:true,empty_witness_prefix:w.prefix.length,empty_cycle:w.cycle.length,elected_prefix:c.fairness[p].elected_nonvacuity.prefix.length}
 }
 return {status:"PASS_INDEPENDENT_FAIR_SCC_READBACK",input_blobs:Object.fromEntries(Object.entries(d).map(([p,x])=>[p,x.sha])),method:"per-state forward reachability and mutual-reachability partition; independent exact component/justice comparison with Kosaraju certificate; occurrence membership and lasso justice recheck",results:res}
}
if(require.main===module){const dir=process.argv[2]||__dirname,pins={"g034a-temporal-contract.json":"277b6d43dc660fb46e1abfe83c5d3b787f5fc392","g034b-reference-certificates.json":"ba155ce4f592ae75b1a167a000091401002002be","g034b-reference-summary.json":"2f957c022c29b332b880dbac98f1a9df37bf9b93","modern-reachable-actions.tsv":"91f74937e9d296bde24142bdc0868f638d967ad7","modern-reachable-properties.tsv":"930ff557f5e2dbb4035be7659214ddf70f14e634","modern-reachable-completion.tsv":"7d362ef862ce3152d97277021307be348a9f6919"},d={};for(const [p,h] of Object.entries(pins)){let b=fs.readFileSync(path.join(dir,p));let sha=crypto.createHash("sha1").update("blob "+b.length+"\0").update(b).digest("hex");if(sha!==h)throw Error("pin "+p);d[p]={sha,content:b.toString("utf8")}}console.log(JSON.stringify(verifyFairReadback(d),null,2))}
module.exports={verifyFairReadback};
