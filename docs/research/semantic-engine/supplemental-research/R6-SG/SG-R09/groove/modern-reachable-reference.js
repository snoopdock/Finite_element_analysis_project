/* G03.3.2: explicit labelled-graph BFS, independent of compact carrier transitions.
 * Node.js, no dependencies. Source-derived reference, not a native GROOVE result.
 * Frozen profile: original start-4, SPO-simple, noninjective, structural dangling.
 */
function buildReference() {
  const I=[1,2,3,4], require=(ok,msg)=>{if(!ok)throw Error(msg);};
  const RULES=["add-proc","first-proc","create-msg","del-proc","forward","discard","discard2","leader"];
  const PROPS=["hasLeader","hasMsg","twoLeaders"];
  const MAX_STATES=50000,MAX_ACTIONS=500000;
  const sort=a=>[...a].sort(), unique=a=>new Set(a).size===a.length;
  const start=["C","C:count=4",...I.flatMap(i=>["P"+i,"P"+i+":follower","P"+i+">next>P"+(i%4+1)])].sort();
  const graphKey=g=>sort(g).join(",");
  // Work with explicit graph rows; compact state only serves as a checked export key.
  function inspect(g) {
    require(unique(g),"duplicate graph row");
    const P=[],M=[],F=[],L=[],N=[],H=[];
    require(g.includes("C")&&g.includes("C:count=4"),"counter");
    for(const row of g) {
      let x;
      if(row==="C"||row==="C:count=4")continue;
      if(x=/^P([1-4])$/.exec(row))P.push(+x[1]);
      else if(x=/^M([1-4])$/.exec(row))M.push(+x[1]);
      else if(x=/^P([1-4]):follower$/.exec(row))F.push(+x[1]);
      else if(x=/^P([1-4]):leader$/.exec(row))L.push(+x[1]);
      else if(x=/^P([1-4])>next>P([1-4])$/.exec(row))N.push([+x[1],+x[2]]);
      else if(x=/^P([1-4])>has>M([1-4])$/.exec(row))H.push([+x[1],+x[2]]);
      else throw Error("unrecognised row: "+row);
    }
    const p=P.sort((a,b)=>a-b), m=M.sort((a,b)=>a-b), h=[0,0,0,0];
    require(L.length<=1&&L.every(v=>v===p[0]),"leader classification");
    require(p.every(v=>F.includes(v)!==L.includes(v))&&F.length+L.length===p.length,"flags");
    require(N.every(([a,b])=>p.includes(a)&&p.includes(b)),"next endpoints");
    require(H.every(([a,b])=>p.includes(a)&&m.includes(b)),"has endpoints");
    for(const [a,b] of H){require(h[b-1]===0&&a>=b,"holder invariant");h[b-1]=a;}
    require(m.every(v=>h[v-1]>0),"orphan message");
    const expected=p.flatMap((v,i)=>i+1<p.length?[[v,p[i+1]]]:L.length?[]:[[v,p[0]]]);
    require(sort(N.map(e=>e.join(">"))).join(",")===sort(expected.map(e=>e.join(">"))).join(","),"topology invariant");
    const key=(p.join("")||"-")+"|"+L.length+"|"+h.join("");
    return {p,m,F,L,N,H,h,key,property:[L.length,m.length,L.length*(L.length-1)]};
  }
  function reconstruct(key) {
    require(/^(-|[1-4]+)\|[01]\|[0-4]{4}$/.test(key),"key format");
    const [ps,bs,hs]=key.split("|"),p=ps==="-"?[]:[...ps].map(Number),b=+bs,h=[...hs].map(Number);
    require(unique(p)&&p.join("")===sort(p).join("")&&(!b||p.length),"key carrier");
    let g=["C","C:count=4"];
    for(let i=0;i<p.length;i++){
      const v=p[i];g.push("P"+v,"P"+v+":"+(b&&i===0?"leader":"follower"));
      if(i+1<p.length)g.push("P"+v+">next>P"+p[i+1]);else if(!b)g.push("P"+v+">next>P"+p[0]);
    }
    h.forEach((v,i)=>{if(v)g.push("M"+(i+1),"P"+v+">has>M"+(i+1));});
    g.sort();require(inspect(g).key===key,"key reconstruction");return g;
  }
  function next(g) {
    const {p,m,F,L,N,H}=inspect(g), out=[];
    const row=(a,l,b)=>"P"+a+">"+l+">"+b;
    function emit(rule,binding,remove,add) {
      const t=new Set(g);
      for(const x of new Set(remove))require(t.delete(x),"missing erased row "+x);
      for(const x of add)t.add(x);
      const target=sort(t);inspect(target);
      out.push({rule,binding,target});
    }
    for(const a of p)if(!m.includes(a))emit("create-msg",[a],[],["M"+a,row(a,"has","M"+a)]);
    // Enumerate structural incidences rather than derive successor topology.
    for(const [a,d] of N)for(const [v,b] of N){
      if(v!==d||!F.includes(d))continue;
      const matched=new Set([row(a,"next","P"+d),row(d,"next","P"+b)]);
      if(H.some(([u])=>u===d))continue;
      const incident=N.filter(([u,v])=>u===d||v===d).map(([u,v])=>row(u,"next","P"+v));
      if(incident.some(e=>!matched.has(e)))continue;
      emit("del-proc",[a,d,b],["P"+d,"P"+d+":follower",...incident],
        a!==d&&b!==d?[row(a,"next","P"+b)]:[]);
    }
    for(const [u,m] of H)for(const [a,v] of N){
      if(a!==u)continue;
      const hold=row(u,"has","M"+m),link=row(u,"next","P"+v);
      if(F.includes(v)&&m<v)emit("forward",[u,m,v],[hold],[row(v,"has","M"+m)]);
      if(m>v)emit("discard",[u,m,v],[hold,"M"+m],[]);
      if(L.includes(v))emit("discard2",[u,m,v],[hold,"M"+m],[]);
      if(F.includes(v)&&m===v)emit("leader",[u,m,v],[hold,"M"+m,link,"P"+v+":follower"],["P"+v+":leader"]);
    }
    return out;
  }
  const initial=inspect(start).key, states=new Map([[initial,start]]), todo=[initial], parent=new Map(), depth=new Map([[initial,0]]);
  const rows=[],ruleCounts=Object.fromEntries(RULES.map(r=>[r,0])), observations=new Map(), byPopulation={},byElection={0:0,1:0};
  const deadlocks=[],selfLoops=[],singletonDeletes=[],selfElections=[],propertyBindings={hasLeader:0,hasMsg:0,twoLeaders:0};
  const arcsBySource=new Map();
  for(let i=0;i<todo.length;i++){
    const s=todo[i],g=states.get(s),v=inspect(g);
    require(graphKey(reconstruct(s))===graphKey(g),"projection not injective");
    const actions=next(g), local=new Set();
    observations.set(s,v.property);
    byPopulation[v.p.length]=(byPopulation[v.p.length]||0)+1;byElection[v.L.length]++;
    PROPS.forEach((p,j)=>propertyBindings[p]+=v.property[j]);
    if(!actions.length)deadlocks.push(s);
    for(const {rule,binding,target} of actions){
      const t=inspect(target).key;
      const line=[s,rule,binding.join(","),t].join("\t");
      require(!local.has(line),"duplicate binding");local.add(line);rows.push(line);ruleCounts[rule]++;
      require(rows.length<=MAX_ACTIONS,"action limit");
      if(!states.has(t)){
        require(states.size<MAX_STATES,"state limit");
        states.set(t,target);todo.push(t);parent.set(t,line);depth.set(t,depth.get(s)+1);
      }else require(graphKey(states.get(t))===graphKey(target),"projection collision");
      if(s===t)selfLoops.push(line);
      if(rule==="del-proc"&&binding.every(x=>x===binding[0]))singletonDeletes.push(line);
      if(rule==="leader"&&binding[0]===binding[2])selfElections.push(line);
    }
    arcsBySource.set(s,local);
  }
  require(todo.length===states.size&&arcsBySource.size===states.size,"frontier incomplete");
  require(rows.length===new Set(rows).size,"duplicate occurrence");
  const support=sort(new Set(rows.map(l=>{const [s,r,,t]=l.split("\t");return [s,r,t].join("\t");})));
  const unlabelled=new Set(rows.map(l=>{const [s,,,t]=l.split("\t");return s+"\t"+t;}));
  const selfSupport=support.filter(l=>{const [s,,t]=l.split("\t");return s===t;});
  // Independent certificate checker: every state has a strictly descending
  // parent chain; every complete successor census is present and closed.
  function verify(st,arcs,parents) {
    require(st.has(initial)&&parents.size===st.size-1&&!parents.has(initial),"root certificate");
    const set=new Set(arcs);require(set.size===arcs.length,"duplicate arc");
    const expected=new Set();
    for(const [s,g] of st){
      require(inspect(g).key===s&&graphKey(reconstruct(s))===graphKey(g),"state key");
      if(s!==initial){
        const edge=parents.get(s);require(set.has(edge),"missing parent edge");
        const [u,,,v]=edge.split("\t");
        require(v===s&&st.has(u)&&depth.get(u)+1===depth.get(s),"parent rank");
      }
      for(const {rule,binding,target} of next(g)){
        const t=inspect(target).key;require(st.has(t),"unexplored successor");
        expected.add([s,rule,binding.join(","),t].join("\t"));
      }
    }
    require(expected.size===set.size&&[...expected].every(e=>set.has(e)),"inexact transition relation");
  }
  verify(states,rows,parent);
  let negative=0;
  function rejects(f){let rejected=false;try{f()}catch(e){rejected=true;}require(rejected,"negative control accepted");negative++;}
  rejects(()=>verify(states,rows.slice(1),parent));
  rejects(()=>verify(states,[...rows,rows[0]],parent));
  rejects(()=>verify(states,[...rows,initial+"\tfirst-proc\t1\t"+initial],parent));
  rejects(()=>{let p=new Map(parent);p.delete(todo[1]);verify(states,rows,p);});
  rejects(()=>{let s=new Map(states);s.delete(todo.at(-1));verify(s,rows,parent);});
  rejects(()=>{let s=new Map(states);s.set(initial,["C","C:count=4"]);verify(s,rows,parent);});
  const stateRows=sort(states.keys()).map(s=>{
    const v=inspect(states.get(s));const p=parent.get(s);
    return [s,...v.property,depth.get(s),p||"-"].join("\t");
  });
  const propertyTruth={};PROPS.forEach((p,i)=>propertyTruth[p]=[...observations.values()].filter(v=>v[i]>0).length);
  // Truth-labelled property-loop support, not native property occurrences.
  const Q=sort([...observations].flatMap(([s,v])=>PROPS.filter((_,i)=>v[i]>0).map(p=>[s,p,s].join("\t"))));
  const completion=sort(deadlocks.map(s=>[s,"deadlock-completion",s].join("\t")));
  const trace=t=>{let path=[];while(t!==initial){let l=parent.get(t);require(l,"missing trace");path.push(l);t=l.split("\t")[0];}return path.reverse();};
  const empty="-|0|0000";
  const summary={status:"PASS_CONDITIONAL_REACHABLE_REFERENCE_NOT_NATIVE",initial,
    states:states.size,actionOccurrences:rows.length,labelledSupport:support.length,unlabelledSupport:unlabelled.size,
    byPopulation,byElection,ruleCounts,propertyTruth,propertyBindingCounts:propertyBindings,propertyLoopSupport:Q.length,
    transformerSelfLoopOccurrences:selfLoops.length,transformerSelfLoopSupport:selfSupport.length,
    transformerSelfLoopStates:new Set(selfLoops.map(l=>l.split("\t")[0])).size,
    transformerDeadlocks:deadlocks.length,deadlocksWithLeader:deadlocks.filter(s=>observations.get(s)[0]>0).length,
    deadlockCompletionEdges:completion.length,nRelationLabelledSupport:support.length+Q.length,
    tRelationLabelledSupport:support.length+completion.length,
    singletonDeletionOccurrences:singletonDeletes.length,selfElectionOccurrences:selfElections.length,
    maximumDiscoveryDepth:Math.max(...depth.values()),frontierRemaining:todo.length-arcsBySource.size,
    reachabilityCertificates:parent.size,closureChecks:states.size,corruptionControls:negative,
    emptyReachable:states.has(empty),emptyShortestTrace:states.has(empty)?trace(empty):null,
    selfLoopExample:selfLoops.length?{arc:selfLoops[0],trace:trace(selfLoops[0].split("\t")[0])}:null,
    budgets:{states:MAX_STATES,actionOccurrences:MAX_ACTIONS},
    scope:"Conditional source-derived transformer relation; property truth loops and deadlock completion separate; no native or temporal verdict."};
  return {summary,states:stateRows.join("\n")+"\n",actions:sort(rows).join("\n")+"\n",support:support.join("\n")+"\n",
    properties:Q.join("\n")+"\n",completion:completion.join("\n")+"\n"};
}
if(typeof module!=="undefined"&&module.exports)module.exports={buildReference};
if(typeof require!=="undefined"&&typeof module!=="undefined"&&require.main===module){
  const fs=require("node:fs"),path=require("node:path"),out=process.argv[2];
  const r=buildReference();
  if(!out)console.log(JSON.stringify(r.summary,null,2));
  else{fs.mkdirSync(out,{recursive:true});for(const [k,v] of Object.entries(r))
    fs.writeFileSync(path.join(out,k==="summary"?"modern-reachable-summary.json":"modern-reachable-"+k+".tsv"),k==="summary"?JSON.stringify(v,null,2)+"\n":v);}
}
