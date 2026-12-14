/* G03.3.1 independent finite-domain derivation check, not a native GROOVE oracle.
 * Run with Node.js. No dependencies; no full reachable-state BFS in this step.
 * Source-derived hypotheses: singleton deletion and self-forward are included.
 */
function checkModernDomain() {
  const I=[1,2,3,4], must=(ok,msg)=>{if(!ok)throw Error(msg);};
  const key=x=>JSON.stringify(x), sorted=a=>[...a].sort((a,b)=>a-b);
  const pairSort=a=>[...a].sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
  // Compact model: p sorted live IDs, elected boolean, h[message-1]=owner or 0.
  // Counter fixed at 4; topology determined by p/elected.
  function valid(s){
    return Array.isArray(s.p)&&s.p.every((p,i)=>I.includes(p)&&(!i||s.p[i-1]<p))
      &&typeof s.elected==="boolean"&&(!s.elected||s.p.length>0)
      &&Array.isArray(s.h)&&s.h.length===4
      &&s.h.every((p,i)=>p===0||(s.p.includes(p)&&p>=i+1));
  }
  function next(s,p){
    const i=s.p.indexOf(p);
    if(i<0)throw Error("absent process");
    return i+1<s.p.length?s.p[i+1]:s.elected?0:s.p[0];
  }
  function graph(s){
    must(valid(s),"invalid compact state");
    return {c:4,p:s.p.slice(),f:s.p.filter(p=>!s.elected||p!==s.p[0]),
      l:s.elected?[s.p[0]]:[],m:I.filter(m=>s.h[m-1]!==0),
      n:s.p.map(p=>[p,next(s,p)]).filter(e=>e[1]!==0),
      h:pairSort(I.filter(m=>s.h[m-1]!==0).map(m=>[s.h[m-1],m]))};
  }
  function canonical(g){
    return key({c:g.c,p:sorted(g.p),f:sorted(g.f),l:sorted(g.l),m:sorted(g.m),
      n:pairSort(g.n),h:pairSort(g.h)});
  }
  function decode(g){
    must(g.c===4,"counter");
    must(g.l.length<=1,"leader count");
    const s={p:sorted(g.p),elected:g.l.length===1,h:[0,0,0,0]};
    for(const [p,m] of g.h){
      must(I.includes(m)&&s.h[m-1]===0&&s.p.includes(p),"unique message holder");
      s.h[m-1]=p;
    }
    must(valid(s)&&canonical(graph(s))===canonical(g),"outside derived carrier: "+canonical(g));
    return s;
  }
  // Optimised algebraic relation on compact carrier.
  function compact(s){
    must(valid(s),"bad source");let out=[];
    const emit=(rule,match,p,elected,h)=>{
      let t={p,elected,h};must(valid(t),"compact successor invalid");
      out.push({rule,match,t});
    };
    for(const p of s.p) {
      if(s.h[p-1]===0) {
        const h=s.h.slice();h[p-1]=p;emit("create-msg",[p],s.p.slice(),s.elected,h);
      }
      // A follower needs both predecessor and successor; the leader/minimum
      // and the path end do not satisfy this. In a ring singleton aliases.
      const i=s.p.indexOf(p),q=next(s,p);
      const pred=i>0?s.p[i-1]:s.elected?0:s.p.at(-1);
      if(q&&pred&&(!s.elected||i!==0)&&!s.h.includes(p))
        emit("del-proc",[pred,p,q],s.p.filter(x=>x!==p),s.elected,s.h.slice());
    }
    for(const m of I){
      const p=s.h[m-1];if(!p)continue;
      const q=next(s,p);if(!q)continue;
      const follower=!s.elected||q!==s.p[0];
      if(m<q&&follower){
        const h=s.h.slice();h[m-1]=q;emit("forward",[p,m,q],s.p.slice(),s.elected,h);
      }
      if(m>q){
        const h=s.h.slice();h[m-1]=0;emit("discard",[p,m,q],s.p.slice(),s.elected,h);
      }
      if(!follower){
        const h=s.h.slice();h[m-1]=0;emit("discard2",[p,m,q],s.p.slice(),s.elected,h);
      }
      if(m===q&&follower){
        const h=s.h.slice();h[m-1]=0;emit("leader",[p,m,q],s.p.slice(),true,h);
      }
    }
    return out;
  }
  // Independent relational matching: enumerate all typed bindings without
  // a distinctness restriction; inspect actual next/has/flag relations.
  // Execute explicit set deletion/creation with endpoint-survival filtering.
  function relational(g){
    const has=(a,u,v)=>a.some(e=>e[0]===u&&e[1]===v);
    const without=(a,u,v)=>a.filter(e=>e[0]!==u||e[1]!==v);
    const add=(a,u,v)=>has(a,u,v)?a:[...a,[u,v]];
    const cp=()=>JSON.parse(key(g)),out=[];
    const emit=(rule,match,t)=>out.push({rule,match,t:decode(t)});
    for(const p of g.p)if(!g.m.includes(p)){
      let t=cp();t.m.push(p);t.h.push([p,p]);emit("create-msg",[p],t);
    }
    for(const a of g.p)for(const d of g.f)for(const b of g.p){
      if(!has(g.n,a,d)||!has(g.n,d,b))continue;
      // Exact residual structural incidence for the erased Proc: matched
      // predecessor/successor edges and its follower flag; nr is value-target.
      if(g.h.some(e=>e[0]===d)||g.l.includes(d))continue;
      if(g.n.some(([u,v])=>(u===d||v===d)&&!(u===a&&v===d)&&!(u===d&&v===b)))continue;
      let t=cp();t.p=t.p.filter(x=>x!==d);t.f=t.f.filter(x=>x!==d);
      t.n=t.n.filter(([u,v])=>u!==d&&v!==d);
      if(t.p.includes(a)&&t.p.includes(b))t.n=add(t.n,a,b);
      emit("del-proc",[a,d,b],t);
    }
    for(const p of g.p)for(const m of g.m)for(const q of g.p){
      if(!has(g.h,p,m)||!has(g.n,p,q))continue;
      // Unique has incidence is required by the carrier; strict structural
      // dangling would forbid any additional unmatched holder of erased Msg.
      if(m<q&&g.f.includes(q)){
        let t=cp();t.h=add(without(t.h,p,m),q,m);emit("forward",[p,m,q],t);
      }
      const erase=(rule,elect)=>{
        let t=cp();t.m=t.m.filter(x=>x!==m);t.h=t.h.filter(e=>e[1]!==m);
        if(elect){t.n=without(t.n,p,q);t.f=t.f.filter(x=>x!==q);t.l.push(q);}
        emit(rule,[p,m,q],t);
      };
      if(m>q)erase("discard",false);
      if(g.l.includes(q))erase("discard2",false);
      if(m===q&&g.f.includes(q))erase("leader",true);
    }
    return out;
  }
  const occurrences=a=>a.map(e=>key([e.rule,e.match,e.t])).sort();
  const observations=g=>({hasLeader:g.l.length,hasMsg:g.m.length,
    twoLeaders:g.l.length*(g.l.length-1)});
  const domain=[],byPopulation={},formulas={};
  for(let mask=0;mask<16;mask++){
    const p=I.filter(i=>mask&(1<<(i-1)));
    const choices=I.map(m=>[0,...p.filter(q=>q>=m)]);
    const expected=choices.reduce((a,b)=>a*b.length,1)*(p.length?2:1);
    formulas[p.join(",")||"empty"]=expected;
    let count=0;
    for(const a of choices[0])for(const b of choices[1])for(const c of choices[2])for(const d of choices[3])
      for(const elected of p.length?[false,true]:[false]){
        const s={p:p.slice(),elected,h:[a,b,c,d]};domain.push(s);count++;
      }
    must(count===expected,"domain count");
    byPopulation[p.length]=(byPopulation[p.length]||0)+count;
  }
  const domainKeys=new Set(domain.map(key));
  must(domainKeys.size===domain.length,"duplicate compact domain");
  const graphKeys=new Set(),counts={},perCase={};let arcs=0,loops=0,deadlocks=0;
  for(const s of domain){
    let g=graph(s);must(key(decode(g))===key(s),"roundtrip");
    must(!graphKeys.has(canonical(g)),"projection collision");graphKeys.add(canonical(g));
    let a=compact(s),b=relational(g);
    must(key(occurrences(a))===key(occurrences(b)),"relation discrepancy "+key(s));
    must(new Set(occurrences(a)).size===a.length,"duplicate action binding");
    must(observations(g).twoLeaders===0,"two leaders");
    if(!a.length)deadlocks++;
    for(const e of a){
      must(domainKeys.has(key(e.t)),"domain not closed");
      arcs++;counts[e.rule]=(counts[e.rule]||0)+1;
      if(key(e.t)===key(s))loops++;
      if(e.rule==="del-proc"&&e.match[0]===e.match[1])perCase.singletonDeletion=(perCase.singletonDeletion||0)+1;
      if(e.rule==="forward"&&key(e.t)===key(s))perCase.selfForward=(perCase.selfForward||0)+1;
      if(e.rule==="leader"&&e.match[0]===e.match[2])perCase.selfElection=(perCase.selfElection||0)+1;
    }
  }
  must(!counts.discard2&&!counts["first-proc"]&&!counts["add-proc"],"unreachable rules");
  const initial={p:I.slice(),elected:false,h:[0,0,0,0]};
  must(compact(initial).length===8,"initial census");
  function replay(steps){
    let s=initial,trace=[];
    for(const [rule,match] of steps){
      const hits=compact(s).filter(e=>e.rule===rule&&key(e.match)===key(match));
      must(hits.length===1,"trace mismatch "+rule+" "+match);
      trace.push({source:s,rule,match,target:hits[0].t});s=hits[0].t;
    }
    return {trace,terminal:s};
  }
  const empty=replay([["del-proc",[3,4,1]],["del-proc",[2,3,1]],["del-proc",[1,2,1]],["del-proc",[1,1,1]]]);
  must(empty.terminal.p.length===0&&compact(empty.terminal).length===0,"empty deadlock");
  const alias=replay([["create-msg",[1]],["forward",[1,1,2]],["del-proc",[4,1,2]],["del-proc",[3,4,2]],["del-proc",[2,3,2]],["forward",[2,1,2]],["create-msg",[2]],["leader",[2,2,2]],["create-msg",[2]]]);
  must(alias.terminal.elected&&alias.terminal.h[0]===2&&!alias.terminal.p.includes(1)&&compact(alias.terminal).length===0,"orphan terminal");
  must(key(alias.trace[5].source)===key(alias.trace[5].target),"self-forward loop");
  const mutations=[
    g=>{g.c=3;},g=>{g.p.push(1);},g=>{g.n.push([1,3]);},
    g=>{g.l.push(2);},g=>{g.m.push(3);g.h.push([1,3]);},
    g=>{g.m.push(1);g.h.push([1,1],[2,1]);},
    g=>{g.m.push(1);},g=>{g.n.pop();}
  ];
  for(const mutate of mutations){let g=graph(initial);mutate(g);let rejected=false;try{decode(g)}catch(e){rejected=true}must(rejected,"corruption accepted");}
  return {status:"PASS_CONDITIONAL_FINITE_DOMAIN_DERIVATION_NOT_NATIVE",domainStates:domain.length,
    domainByPopulation:byPopulation,subsetDomainCounts:formulas,domainActionOccurrences:arcs,
    domainRuleCounts:counts,domainTransformerSelfLoops:loops,domainDeadlocks:deadlocks,
    discriminatorCounts:perCase,roundtrips:domain.length,relationalAgreement:domain.length,
    corruptionControls:mutations.length,initialActions:compact(initial),emptyTrace:empty,aliasTrace:alias,
    scope:"All invariant-carrier states, not reachable-state BFS. Native singleton deletion, self-forward, self-election and full proof/GTS correspondence still pending."};
}
if(typeof module!=="undefined"&&module.exports)module.exports={checkModernDomain};
console.log(JSON.stringify(checkModernDomain(),null,2));
