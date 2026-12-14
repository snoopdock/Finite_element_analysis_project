/* Research-only conditional model of recovered historical grammar; no native GROOVE invocation. Run with Node.js. */
function referenceModel(policy) {
  // Independent, source-derived finite profile; not a GROOVE interpreter.
  // P: 0 absent, 1 follower, 2 leader; N: next target, 0 none; M: owner by message nr, 0 absent.
  // Indices 0..3 correspond to ids 1..4. Counter fixed at 4.
  const key=s=>JSON.stringify(s), init=[[1,1,1,1],[2,3,4,1],[0,0,0,0]];
  const valid=s=>{
    const [P,N,M]=s;
    return s.length===3&&s.every(a=>a.length===4)&&P.every(v=>Number.isInteger(v)&&v>=0&&v<=2)
      &&N.every((v,i)=>Number.isInteger(v)&&v>=0&&v<=4&&(!v||P[i]&&P[v-1]))
      &&M.every(v=>Number.isInteger(v)&&v>=0&&v<=4&&(!v||P[v-1]))
      &&N.every((v,i)=>P[i]||v===0);
  };
  function succ(s){
    const [P,N,M]=s,r=[];
    function add(rule,match,mut){let t=s.map(a=>a.slice());mut(...t);if(!valid(t))throw Error("bad successor");r.push({rule,match,t:key(t)});}
    for(let i=0;i<4;i++)if(P[i]&&M[i]===0)add("create-msg",[i+1],(p,n,m)=>m[i]=i+1);
    for(let j=0;j<4;j++)if(M[j]){
      const i=M[j]-1,k=N[i]-1;
      if(k<0||!P[k]||policy==="injective"&&k===i)continue;
      if(j>k)add("discard",[i+1,j+1,k+1],(p,n,m)=>m[j]=0);
      if(P[k]===2)add("discard2",[i+1,j+1,k+1],(p,n,m)=>m[j]=0);
      if(j<k&&P[k]===1)add("forward",[i+1,j+1,k+1],(p,n,m)=>m[j]=k+1);
      if(j===k&&P[k]===1)add("leader",[i+1,j+1,k+1],(p,n,m)=>{m[j]=0;n[i]=0;p[k]=2;});
    }
    for(let j=0;j<4;j++)if(P[j]===1&&N[j]&&!M.includes(j+1)){
      const k=N[j]-1;
      if(k===j)continue; // deleted node cannot also be a preserved endpoint in this reference profile
      for(let i=0;i<4;i++)if(i!==j&&P[i]&&N[i]===j+1&&(policy!=="injective"||i!==k)){
        // All incoming next edges to erased node must be in the match.
        if(N.some((v,l)=>v===j+1&&l!==i))continue;
        add("del-proc",[i+1,j+1,k+1],(p,n,m)=>{p[j]=0;n[j]=0;n[i]=k+1;});
      }
    }
    return r;
  }
  const start=key(init),states=[start],seen=new Set(states),adj=new Map(),rev=new Map(),maxStates=50000,maxTransitions=500000;
  let transitions=0,deadlocks=0,maxMessages=0,maxProcesses=0;
  for(let i=0;i<states.length;i++){
    const s=states[i],data=JSON.parse(s);if(!valid(data))throw Error("invalid state");const next=succ(data);
    transitions+=next.length;if(transitions>maxTransitions)throw Error("transition cap, unknown");
    if(next.length===0)deadlocks++;
    maxMessages=Math.max(maxMessages,data[2].filter(Boolean).length);
    maxProcesses=Math.max(maxProcesses,data[0].filter(Boolean).length);
    adj.set(s,next);
    for(const e of next){if(!seen.has(e.t)){if(states.length>=maxStates)throw Error("state cap, unknown");seen.add(e.t);states.push(e.t);}if(!rev.has(e.t))rev.set(e.t,new Set());rev.get(e.t).add(s);}
  }
  const leaders=s=>JSON.parse(s)[0].filter(v=>v===2).length;
  const Q=states.filter(s=>leaders(s)>0),back=new Set(Q),queue=Q.slice();
  for(let i=0;i<queue.length;i++)for(const p of rev.get(queue[i])||[])if(!back.has(p)){back.add(p);queue.push(p);}
  let s=start;const lasso=[];
  for(const [rule,match] of [["create-msg",[2]],["forward",[2,2,3]],["forward",[3,2,4]],["discard",[4,2,1]]]){
    let e=adj.get(s).find(e=>e.rule===rule&&JSON.stringify(e.match)===JSON.stringify(match));if(!e)throw Error("lasso not found");lasso.push({from:JSON.parse(s),rule,match,to:JSON.parse(e.t)});s=e.t;
  }
  if(s!==start||lasso.some(e=>e.from[0].includes(2)||e.to[0].includes(2)))throw Error("bad lasso");
  // Check all stored arcs target known and all reached states enumerated.
  if(adj.size!==seen.size||states.some(s=>adj.get(s).some(e=>!seen.has(e.t))))throw Error("closure failure");
  return {policy,status:"COMPLETE_CONDITIONAL_REFERENCE_NOT_NATIVE",states:states.length,transitions,deadlocks,maxMessages,maxProcesses,leaderStates:Q.length,statesReachingLeader:back.size,AG_not_twoLeaders:states.every(s=>leaders(s)<2),AG_EF_hasLeader:back.size===states.length,universal_GF_hasLeader:false,rawLasso:lasso,limits:{states:maxStates,transitions:maxTransitions}};
}
console.log(JSON.stringify([referenceModel('injective'),referenceModel('preserved-endpoint-alias')],null,2));
