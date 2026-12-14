/* G03.3.2 offline verification of frozen reference rows and exact predecessor agreement.
 * Node.js, no dependencies. Usage: node verify-modern-reachable-reference.js [directory]
 * No native runtime, no rewriting source evidence.
 */
function verifyFrozen(files, priorText, currentText) {
  const check=(v,m)=>{if(!v)throw Error(m);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const rows=s=>{check(s.endsWith("\n"),"missing final newline");return s.slice(0,-1).split("\n");};
  const sorted=a=>[...a].sort(), canonical=a=>same(a,sorted(new Set(a)));
  const summary=JSON.parse(files.summary), stateRows=rows(files.states), actions=rows(files.actions),
    support=rows(files.support), properties=rows(files.properties), completion=rows(files.completion);
  const current=Function(currentText+"\nreturn buildReference();")();
  for(const name of ["states","actions","support","properties","completion"])check(files[name]===current[name],"frozen "+name+" differs from recomputation");
  for(const [k,v] of Object.entries(current.summary))check(same(summary[k],v),"summary "+k);
  // Parse persisted evidence independently of the BFS implementation.
  const states=new Map(), rank=new Map(), parents=new Map(), valuations=new Map();
  const keyPattern=/^(-|[1-4]+)\|[01]\|[0-4]{4}$/;
  for(const row of stateRows){
    const c=row.split("\t"),[s,l,m,t,d]=c;
    check(keyPattern.test(s)&&!states.has(s)&&(c.length===6||c.length===9),"state schema");
    check([l,m,t,d].every(v=>/^(0|[1-9]\d*)$/.test(v)),"numeric schema");
    const [p,e,h]=s.split("|");
    check(+l===+e&&+m===[...h].filter(v=>v!=="0").length&&+t===0,"property bindings");
    states.set(s,row);rank.set(s,+d);valuations.set(s,[+l,+m,+t]);
    if(c.length===9)parents.set(s,c.slice(5).join("\t"));else check(c[5]==="-","root marker");
  }
  check(same([...states.keys()],sorted(states.keys())),"state order");
  check(states.has(summary.initial)&&rank.get(summary.initial)===0&&parents.size===states.size-1&&!parents.has(summary.initial),"root");
  check([actions,support,properties,completion].every(canonical),"sorted unique relation");
  const adj=new Map(), occurrences=new Set(actions), derived=new Set(), unlabelled=new Set(), hist={};
  for(const a of actions){
    const c=a.split("\t"),[s,r,b,t]=c;
    check(c.length===4&&states.has(s)&&states.has(t),"action endpoints");
    check((r==="create-msg"&&/^[1-4]$/.test(b))||
      (["del-proc","forward","discard","leader"].includes(r)&&/^[1-4],[1-4],[1-4]$/.test(b)),"action schema");
    if(!adj.has(s))adj.set(s,[]);
    adj.get(s).push(t);derived.add([s,r,t].join("\t"));unlabelled.add(s+"\t"+t);
    hist[r]=(hist[r]||0)+1;
  }
  for(const [s,a] of parents){
    const [u,,,v]=a.split("\t");check(v===s&&occurrences.has(a)&&rank.get(u)+1===rank.get(s),"parent rank");
  }
  check(same(sorted(derived),support),"support projection");
  const expectedQ=sorted([...valuations].flatMap(([s,v])=>["hasLeader","hasMsg","twoLeaders"].filter((p,i)=>v[i]>0).map(p=>[s,p,s].join("\t"))));
  const expectedC=sorted([...states.keys()].filter(s=>!adj.has(s)).map(s=>[s,"deadlock-completion",s].join("\t")));
  check(same(expectedQ,properties)&&same(expectedC,completion),"property/completion relation");
  let reached=new Set([summary.initial]), layers=[1], depth=0;
  for(;;){
    let enlarged=new Set(reached);
    for(const s of reached)for(const t of adj.get(s)||[])enlarged.add(t);
    const added=[...enlarged].filter(s=>!reached.has(s));
    if(!added.length)break;
    depth++;layers.push(added.length);
    check(added.every(s=>rank.get(s)===depth),"shortest-distance certificate");
    reached=enlarged;
  }
  check(same(sorted(reached),[...states.keys()]),"unreachable state");
  // Expose the prior, already frozen G03.3.1 generators after their own checks.
  // No changes to their transformation operations or persisted source.
  const marker='  return {status:"PASS_CONDITIONAL_FINITE_DOMAIN_DERIVATION_NOT_NATIVE"';
  const entry='console.log(JSON.stringify(checkModernDomain(),null,2));';
  check(priorText.split(marker).length===2&&priorText.split(entry).length===2,"prior source instrumentation boundary");
  const prior=Function(priorText.replace(marker,"  return {domain,compact,relational,graph,observations};\n  "+marker.trimStart()).replace(entry,"return checkModernDomain();"))();
  const key=s=>(s.p.join("")||"-")+"|"+Number(s.elected)+"|"+s.h.join("");
  const arc=(s,e)=>[key(s),e.rule,e.match.join(","),key(e.t)].join("\t");
  check(same(sorted(prior.domain.map(key)),[...states.keys()]),"prior carrier mismatch");
  check(same(sorted(prior.domain.flatMap(s=>prior.compact(s).map(e=>arc(s,e)))),actions),"compact exact occurrence mismatch");
  check(same(sorted(prior.domain.flatMap(s=>prior.relational(prior.graph(s)).map(e=>arc(s,e)))),actions),"relational exact occurrence mismatch");
  check(same(sorted(prior.domain.flatMap(s=>Object.entries(prior.observations(prior.graph(s))).filter(([k,v])=>v>0).map(([k])=>[key(s),k,key(s)].join("\t")))),properties),"prior property mismatch");
  check(same(summary.crossCheck.shortestDistanceLayers,layers)&&summary.crossCheck.fixedPointDepth===depth,"cross-check layer receipt");
  const multi=new Map();
  for(const l of actions){const [s,r,b,t]=l.split("\t");let k=[s,r,t].join("\t");if(!multi.has(k))multi.set(k,[]);multi.get(k).push(b);}
  const histogram={},groups=[];
  for(const [k,v] of multi){histogram[v.length]=(histogram[v.length]||0)+1;if(v.length>1)groups.push({support:k,occurrences:v.length,bindings:v});}
  check(same(histogram,summary.crossCheck.distinctSupportMultiplicityHistogram)&&same(groups,summary.crossCheck.multiplicityGroups),"multiplicity receipt");
  return {status:"PASS_FROZEN_REFERENCE_EXACT_VERIFICATION",states:states.size,actionOccurrences:actions.length,
    labelledSupport:support.length,unlabelledSupport:unlabelled.size,propertyLoopSupport:properties.length,
    deadlockCompletion:completion.length,depth,layers,exactPredecessorGenerators:2,receiptFields:Object.keys(current.summary).length};
}
if(typeof module!=="undefined"&&module.exports)module.exports={verifyFrozen};
if(typeof require!=="undefined"&&typeof module!=="undefined"&&require.main===module){
  const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
  const root=process.argv[2]||__dirname;
  const read=name=>fs.readFileSync(path.join(root,name),"utf8");
  const files={};for(const k of ["states","actions","support","properties","completion","summary"])
    files[k]=read("modern-reachable-"+k+(k==="summary"?".json":".tsv"));
  const prior=read("modern-domain-derivation.js"),current=read("modern-reachable-reference.js");
  const blob=s=>crypto.createHash("sha1").update("blob "+Buffer.byteLength(s)+"\0").update(s).digest("hex");
  if(blob(prior)!=="4f45adac51ec8ad5bb40256bcc80f4dc4e5263b3"||blob(current)!=="1ef4cc7449c78d1bcc6dc26581ef2917b2a7de76")throw Error("source blob pin");
  const result=verifyFrozen(files,prior,current);let rejected=0;
  for(const [k,alter] of [
    ["actions",s=>s.slice(s.indexOf("\n")+1)],
    ["actions",s=>s+s.slice(0,s.indexOf("\n")+1)],
    ["support",s=>s.slice(s.indexOf("\n")+1)],
    ["properties",s=>s.slice(s.indexOf("\n")+1)],
    ["completion",s=>s.slice(s.indexOf("\n")+1)],
    ["states",s=>s.replace(/\t0\t-\n/,"\t9\t-\n")],
    ["summary",s=>JSON.stringify({...JSON.parse(s),states:1080})+"\n"]
  ]){
    const changed=alter(files[k]);if(changed===files[k])throw Error("inert corruption "+k);
    let fail=false;try{verifyFrozen({...files,[k]:changed},prior,current);}catch(e){fail=true;}
    if(!fail)throw Error("corruption accepted "+k);rejected++;
  }
  console.log(JSON.stringify({...result,corruptionControls:rejected},null,2));
}
