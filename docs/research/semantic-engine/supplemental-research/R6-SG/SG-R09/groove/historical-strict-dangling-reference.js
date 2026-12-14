/* G02.3b: independent conditional projected reference; run with Node.js. */
function runReference() {
  "use strict";
  const I=[1,2,3,4], initial=Object.freeze([0,0,0,0,0]), limits={states:1000,arcs:10000};
  const counts={}, tests=[];
  function assert(ok,msg){if(!ok)throw Error(msg);counts[msg]=(counts[msg]||0)+1;}
  function test(name,fn){fn();tests.push(name);}
  function reject(fn){try{fn();}catch(e){return true;}return false;}
  const key=s=>s.join(",");
  function valid(s){return Array.isArray(s)&&s.length===5&&Number.isInteger(s[0])&&[0,1].includes(s[0])&&I.every(j=>Number.isInteger(s[j])&&(s[j]===0||s[j]>=j&&s[j]<=4));}
  function state(s){if(!valid(s))throw Error("invalid projected state "+JSON.stringify(s));return Object.freeze(s.slice());}
  function next(s){
    if(!valid(s))throw Error("invalid source");
    const out=[];
    const put=(rule,j,owner,b=s[0])=>{let t=s.slice();t[0]=b;t[j]=owner;out.push({rule,message:j,target:state(t)});};
    for(const j of I){
      const o=s[j];
      if(!o)put("create-msg",j,j);
      else if(o<4)put("forward",j,o+1);
      else if(!s[0]&&j>1)put("discard",j,0);
      else if(!s[0]&&j===1)put("leader",j,0,1);
    }
    return out;
  }
  const arcKey=(s,a)=>JSON.stringify([key(s),a.rule,a.message,key(a.target)]);
  const setEq=(a,b)=>a.size===b.size&&[...a].every(x=>b.has(x));
  function carrier(){
    const out=[];
    for(const b of [0,1])for(const a of [0,1,2,3,4])for(const c of [0,2,3,4])for(const d of [0,3,4])for(const e of [0,4])out.push(state([b,a,c,d,e]));
    return out;
  }
  function freezeGraph(nodes,edges){return Object.freeze({nodes:Object.freeze(nodes.map(n=>Object.freeze({...n}))),edges:Object.freeze(edges.map(e=>Object.freeze({...e})))});}
  function graph(s){
    if(!valid(s))throw Error("invalid graph input");
    const nodes=[],edges=[];
    const node=(id,type,value)=>nodes.push(value===undefined?{id,type}:{id,type,value});
    const edge=(from,label,to)=>edges.push({from,label,to});
    node("c","Counter");for(const i of I){node("v"+i,"int",i);node("p"+i,"Proc");}
    edge("c","count","v4");
    for(const i of I){edge("p"+i,s[0]&&i===1?"leader":"follower","p"+i);if(!(s[0]&&i===4))edge("p"+i,"next","p"+(i%4+1));}
    for(const i of I){edge("p"+i,"nr","v"+i);if(s[i]){node("m"+i,"Msg");edge("m"+i,"nr","v"+i);edge("p"+s[i],"has","m"+i);}}
    return freezeGraph(nodes,edges);
  }
  const ek=e=>JSON.stringify([e.from,e.label,e.to]);
  function decode(g){
    const fail=msg=>{throw Error("carrier violation: "+msg);};
    if(!g||!Array.isArray(g.nodes)||!Array.isArray(g.edges))fail("shape");
    const ids=new Map();for(const n of g.nodes){if(typeof n.id!=="string"||ids.has(n.id)||!["Counter","Proc","Msg","int"].includes(n.type))fail("node");ids.set(n.id,n);}
    const edgeKeys=new Set();for(const e of g.edges){if(!ids.has(e.from)||!ids.has(e.to)||edgeKeys.has(ek(e)))fail("edge identity/endpoints");edgeKeys.add(ek(e));}
    const nodes=t=>g.nodes.filter(n=>n.type===t), out=(n,l)=>g.edges.filter(e=>e.from===n.id&&e.label===l);
    const values=nodes("int");if(values.length!==4||!setEq(new Set(values.map(n=>n.value)),new Set(I)))fail("value carrier");
    function number(n,l){const es=out(n,l);if(es.length!==1||ids.get(es[0].to).type!=="int")fail("attribute");return ids.get(es[0].to).value;}
    const cs=nodes("Counter");if(cs.length!==1||number(cs[0],"count")!==4)fail("counter");
    const ps=nodes("Proc");if(ps.length!==4)fail("population");
    const pm=new Map();for(const p of ps){const nr=number(p,"nr");if(!I.includes(nr)||pm.has(nr))fail("process number");pm.set(nr,p);}
    let b=0;
    for(const [nr,p] of pm){
      const flags=g.edges.filter(e=>e.from===p.id&&["leader","follower"].includes(e.label));
      if(flags.length!==1||flags[0].to!==p.id)fail("flags");
      if(flags[0].label==="leader"){if(nr!==1)fail("leader number");b=1;}
    }
    const s=[b,0,0,0,0], used=new Set();
    for(const m of nodes("Msg")){
      const nr=number(m,"nr");if(!I.includes(nr)||used.has(nr))fail("duplicate or unknown message nr");used.add(nr);
      const es=g.edges.filter(e=>e.label==="has"&&e.to===m.id);if(es.length!==1||ids.get(es[0].from).type!=="Proc")fail("ownership");
      s[nr]=number(ids.get(es[0].from),"nr");
    }
    if(!valid(s))fail("numeric owner bound");
    // Match all edges to a reconstructed carrier after renaming by semantic role;
    // no unrecognised relation, flag or attribute edge may be silently dropped.
    const names=new Map([[cs[0].id,"c"]]);for(const n of values)names.set(n.id,"v"+n.value);for(const [nr,p] of pm)names.set(p.id,"p"+nr);for(const m of nodes("Msg"))names.set(m.id,"m"+number(m,"nr"));
    const actual=new Set(g.edges.map(e=>ek({from:names.get(e.from),label:e.label,to:names.get(e.to)})));
    const expected=new Set(graph(s).edges.map(ek));if(!setEq(actual,expected)||actual.size!==g.edges.length)fail("edge carrier");
    return state(s);
  }
  // Separate attributed-graph oracle: follows LHS incidence and numerical
  // guards, not the compact transition function or its phase-specific cases.
  // Models strict dangling and simple labelled edges; not a GROOVE interpreter.
  function oracle(g,mutation="none"){
    const out=[],blocked=[],nodes=t=>g.nodes.filter(n=>n.type===t),P=nodes("Proc"),M=nodes("Msg"),C=nodes("Counter");
    const ed=(a,l,b)=>g.edges.find(e=>e.from===a.id&&e.label===l&&e.to===b.id);
    const attr=(n,l)=>g.edges.find(e=>e.from===n.id&&e.label===l);
    const nr=n=>g.nodes.find(x=>x.id===attr(n,"nr").to).value;
    const edge=(a,l,b)=>({from:a.id,label:l,to:b.id});
    function emit(rule,j,removeEdges=[],erase=[],addNodes=[],addEdges=[]){
      const rs=new Set(removeEdges.map(ek)), erased=new Set(erase.map(n=>n.id));
      for(const n of erase){
        const missing=g.edges.filter(e=>(e.from===n.id||e.to===n.id)&&!rs.has(ek(e)));
        if(missing.length&&mutation!=="implicit-delete"){
          blocked.push({rule,message:j,victim:n.id,unmatched:missing.map(e=>e.label).sort()});return;
        }
      }
      const ns=g.nodes.filter(n=>!erased.has(n.id)).concat(addNodes);
      const es=g.edges.filter(e=>!rs.has(ek(e))&&!erased.has(e.from)&&!erased.has(e.to)).concat(addEdges);
      out.push({rule,message:j,target:freezeGraph(ns,es)});
    }
    if(C.some(c=>g.nodes.find(n=>n.id===attr(c,"count").to).value===0))throw Error("oracle outside fixed counter profile");
    for(const p of P){
      const j=nr(p);
      const exists=M.some(m=>nr(m)===j&&(mutation!=="owner-local-nac"||!!ed(p,"has",m)));
      if(!exists||mutation==="ignore-numeric-nac"){
        let id="new-"+p.id;while(g.nodes.some(n=>n.id===id))id+="+";
        const m={id,type:"Msg"};
        emit("create-msg",j,[],[],[m],[edge(p,"has",m),{from:id,label:"nr",to:attr(p,"nr").to}]);
      }
    }
    for(const p of P)for(const q of P){
      const link=ed(p,"next",q);if(!link)continue;
      for(const m of M){
        const has=ed(p,"has",m);if(!has)continue;
        const j=nr(m),k=nr(q),f=ed(q,"follower",q),l=ed(q,"leader",q);
        if(f&&(j<k||mutation==="forbidden-wrap"&&k===1))emit("forward",j,[has],[],[],[edge(q,"has",m)]);
        if(j>k)emit("discard",j,[has,attr(m,"nr")],[m]);
        if(l)emit("discard2",j,[has],[m]);
        if(f&&j===k)emit("leader",j,[has,attr(m,"nr"),link,f],[m],[],[edge(q,"leader",q)]);
      }
      for(const r of P){
        const link2=ed(q,"next",r),f=ed(q,"follower",q);if(link2&&f)emit("del-proc",nr(q),[link,link2,f],[q],[],[edge(p,"next",r)]);
      }
    }
    return {out,blocked};
  }
  function renumber(g){
    const names=new Map(g.nodes.map((n,i)=>[n.id,"renamed-"+(g.nodes.length-i)]));
    return freezeGraph(g.nodes.slice().reverse().map(n=>({...n,id:names.get(n.id)})),g.edges.slice().reverse().map(e=>({...e,from:names.get(e.from),to:names.get(e.to)})));
  }
  const states=[initial], seen=new Map([[key(initial),initial]]), edges=[], arcs=new Set(), parents=new Map(), depth=new Map([[key(initial),0]]);
  for(let i=0;i<states.length;i++){
    const s=states[i],source=key(s),before=key(s);
    for(const a of next(s)){
      const k=arcKey(s,a);assert(!arcs.has(k),"unique projected arc");arcs.add(k);
      const target=key(a.target);edges.push({source,rule:a.rule,message:a.message,target});if(edges.length>limits.arcs)throw Error("arc cap");
      if(!seen.has(target)){if(states.length>=limits.states)throw Error("state cap");seen.set(target,a.target);states.push(a.target);parents.set(target,{source,rule:a.rule,message:a.message,target});depth.set(target,depth.get(source)+1);}
    }
    assert(Object.isFrozen(s)&&key(s)===before,"immutable source");
  }
  const all=carrier();
  test("BFS equals explicit product carrier",()=>assert(setEq(new Set(seen.keys()),new Set(all.map(key))),"full carrier coverage"));
  test("closure and reachable arc targets",()=>assert(edges.every(e=>seen.has(e.source)&&seen.has(e.target)),"closed frontier"));
  const byPhase=[{},{}],observations={hasLeader:0,hasMsg:0,twoLeaders:0},deadlocks=[],rawDeletion={pre:0,post:0},blockedTotals={};
  const graphArcKeys=new Set(), witnessRecords=[], stateRecords=[];
  for(const s of all){
    const k=key(s),g=graph(s);
    assert(key(decode(g))===k,"graph round trip");
    const renamed=renumber(g);assert(key(decode(renamed))===k,"renamed carrier round trip");
    const direct=next(s), expected=new Set(direct.map(a=>arcKey(s,a)));
    for(const a of direct)byPhase[s[0]][a.rule]=(byPhase[s[0]][a.rule]||0)+1;
    const independent=oracle(g), independentRenamed=oracle(renamed);
    const actual=new Set(independent.out.map(a=>arcKey(s,{...a,target:decode(a.target)})));
    const actualRenamed=new Set(independentRenamed.out.map(a=>arcKey(s,{...a,target:decode(a.target)})));
    assert(actual.size===independent.out.length&&setEq(actual,expected),"per-state attributed oracle correspondence");
    assert(actualRenamed.size===independentRenamed.out.length&&setEq(actualRenamed,expected),"renamed oracle correspondence");
    for(const a of actual)graphArcKeys.add(a);
    for(const b of independent.blocked){
      blockedTotals[b.rule]=(blockedTotals[b.rule]||0)+1;
      assert(b.unmatched.includes("nr"),"unmatched attribute witness");
      if(b.rule==="del-proc")rawDeletion[s[0]?"post":"pre"]++;
    }
    const props={hasLeader:s[0]===1,hasMsg:s.slice(1).some(Boolean),twoLeaders:false};
    for(const p of Pnames())if(props[p])observations[p]++;
    if(!direct.length)deadlocks.push(k);
    stateRecords.push({key:k,phase:s[0],owners:s.slice(1),properties:props,transformer_outdegree:direct.length});
    // Construct independently of BFS parents and replay against transition relation.
    const actions=[];
    if(s[0])actions.push(["create-msg",1],["forward",1],["forward",1],["forward",1],["leader",1]);
    for(const j of I)if(s[j]){actions.push(["create-msg",j]);for(let p=j;p<s[j];p++)actions.push(["forward",j]);}
    let current=initial;const steps=[];
    for(const [rule,message] of actions){
      const hits=next(current).filter(a=>a.rule===rule&&a.message===message);
      assert(hits.length===1,"constructive witness step");
      steps.push({source:key(current),rule,message,target:key(hits[0].target)});current=hits[0].target;
    }
    assert(key(current)===k,"constructive witness target");
    // Independently replay BFS parent chain, check no cycles and path length.
    let p=k,path=[];while(p!==key(initial)){if(path.length>=states.length||!parents.has(p))throw Error("bad parent");const e=parents.get(p);path.push(e);p=e.source;}
    path.reverse();assert(path.length===depth.get(k)&&path.every(e=>arcs.has(JSON.stringify([e.source,e.rule,e.message,e.target]))),"BFS parent witness");
    witnessRecords.push({target:k,constructive:steps,bfs:path});
  }
  function Pnames(){return ["hasLeader","hasMsg","twoLeaders"];}
  test("two independently encoded full relations agree",()=>assert(setEq(graphArcKeys,arcs),"full labelled relation equality"));
  test("analytic transition counts",()=>{
    assert(states.length===240&&edges.length===806,"240 states 806 arcs");
    for(const [phase,expected] of [[0,{"create-msg":154,forward:172,discard:130,leader:24}],[1,{"create-msg":154,forward:172}]]){
      assert(JSON.stringify(Object.entries(byPhase[phase]).sort())===JSON.stringify(Object.entries(expected).sort()),"phase rule counts");
    }
    assert(deadlocks.length===1&&deadlocks[0]==="1,4,4,4,4","unique transformer deadlock");
  });
  const fixtures=[];
  test("synthetic discard2 dangling witness",()=>{
    const g=graph(state([1,0,0,0,4]));
    const fixture=freezeGraph(g.nodes,[...g.edges,{from:"p4",label:"next",to:"p1"}]);
    const b=oracle(fixture);
    const hits=b.blocked.filter(x=>x.rule==="discard2");
    assert(hits.length===1&&hits[0].unmatched.join(",")==="nr","discard2 blocked by nr");
    assert(!b.out.some(x=>x.rule==="discard2"),"no admitted discard2 in fixture");
    assert(reject(()=>decode(fixture)),"fixture excluded from reachable carrier");
    const bad=oracle(fixture,"implicit-delete").out.find(x=>x.rule==="discard2");
    assert(!!bad,"implicit-delete mutant admits discard2");
    fixtures.push({name:"synthetic-discard2",notReachable:true,blocked:hits});
  });
  test("strict state validation and malformed carrier rejection",()=>{
    for(const s of [[0,0,1,0,0],[2,0,0,0,0],[0,0,0,0],[0,1.5,0,0,0],[0,"1",0,0,0],[false,0,0,0,0],[0,0,0,0,5]])assert(reject(()=>state(s)),"invalid state rejected");
    const g=graph(state([0,1,0,0,0]));
    for(const bad of [
      freezeGraph(g.nodes,[...g.edges,{...g.edges[0]}]),
      freezeGraph(g.nodes,g.edges.filter(e=>!(e.from==="m1"&&e.label==="nr"))),
      freezeGraph(g.nodes,[...g.edges,{from:"p2",label:"has",to:"m1"}]),
      freezeGraph(g.nodes,[...g.edges,{from:"p2",label:"leader",to:"p2"}]),
      freezeGraph(g.nodes,[...g.edges,{from:"p1",label:"unexpected",to:"p2"}]),
      freezeGraph([...g.nodes,{id:"extra",type:"int",value:5}],g.edges)
    ])assert(reject(()=>decode(bad)),"invalid graph rejected");
  });
  const mutations=[];
  function mutationProbe(name,s,mutant,rule,message){
    const g=graph(state(s)),bad=oracle(g,mutant).out.filter(a=>a.rule===rule&&a.message===message&&reject(()=>decode(a.target)));
    assert(bad.length>0,"mutation caught "+name);
    mutations.push({name,source:key(s),rule,message,invalidTargets:bad.length,witness:bad[0].target});
  }
  test("semantic mutation discrimination",()=>{
    mutationProbe("NAC ignored (symbolic-control surrogate, not TERM interpreter)",[0,0,2,0,0],"ignore-numeric-nac","create-msg",2);
    mutationProbe("owner-local instead of global NAC",[0,0,3,0,0],"owner-local-nac","create-msg",2);
    mutationProbe("implicit dangling-edge deletion",[0,0,0,0,0],"implicit-delete","del-proc",2);
    mutationProbe("forbidden wrap of message 2",[0,0,4,0,0],"forbidden-wrap","forward",2);
    const changed=new Set(arcs);const first=edges[0];changed.delete(JSON.stringify([first.source,first.rule,first.message,first.target]));changed.add(JSON.stringify([first.source,"wrong-rule",first.message,first.target]));
    assert(changed.size===arcs.size&&!setEq(changed,arcs),"same count wrong labelled relation rejected");
    mutations.push({name:"same-size wrong labelled relation",source:first.source,rule:first.rule,message:first.message});
  });
  const lassoActions=[["create-msg",2],["forward",2],["forward",2],["discard",2]],lasso=[];let current=initial;
  for(const [rule,message] of lassoActions){const a=next(current).find(x=>x.rule===rule&&x.message===message);if(!a)throw Error("cycle missing");lasso.push({source:key(current),rule,message,target:key(a.target)});current=a.target;}
  test("original projected cycle replay",()=>assert(key(current)===key(initial)&&lasso.every(e=>e.source.startsWith("0,")&&e.target.startsWith("0,")),"projected cycle closes without leader"));
  return {summary:{status:"PASS_CONDITIONAL_PROJECTED_REFERENCE",profile:"G02.3b-original-grammar-configured-algebra-strict-dangling",grammarSHA256:"a2a1f146c3d689001d96f02acd9fa468658520a2a6ca57e754bd331b3ec5ce71",predecessor:"e1e62a3abcc695abe0efc70104bee1673bd060b8",states:states.length,arcs:edges.length,phaseStates:[120,120],byPhase,observations,transformerDeadlocks:deadlocks,rawDeletion,blockedTotals,constructiveWitnesses:witnessRecords.length,maximumConstructiveLength:Math.max(...witnessRecords.map(w=>w.constructive.length)),maximumBfsDepth:Math.max(...depth.values()),frontier:0,limits,tests,assertionCounts:counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0),mutations:mutations.map(({witness,...m})=>m),scope:"Conditional projected relation only; no native GTS exploration, property transition multiplicities or CTL/LTL qualification."},relation:{states:stateRecords,arcs:edges},witnesses:{reachability:witnessRecords,mutations,fixtures,projectedCycle:lasso}};
}
const result = runReference();
const fs = require('fs');
if (process.argv[2]) fs.writeFileSync(process.argv[2], JSON.stringify(result,null,2)+'\n');
else console.log(JSON.stringify(result.summary,null,2));
