"use strict";
// M1e-B4 detached finite discriminators; no repository imports.
function run() {
 const results=[]; let group;
 function start(name){group={name,cases:0,assertions:0,passed:0};results.push(group)}
 function check(x){group.assertions++; if(!x)throw Error(group.name+" case "+group.cases+" assertion "+group.assertions); group.passed++}
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const sub=(a,b)=>(a&b)===a;
 const clauses=[[],[1],[-1],[2],[-2],[1,2],[1,-2],[-1,2],[-1,-2]];
 const val=(l,m)=>((m>>(Math.abs(l)-1))&1)===(l>0?1:0);
 const models=F=>[0,1,2,3].filter(m=>F.every(c=>c.some(l=>val(l,m))));
 const norm=c=>[...new Set(c)].sort((a,b)=>a-b);
 function up(F,assumptions){
  const as=new Map();
  function add(l){const v=Math.abs(l),b=l>0;if(as.has(v)&&as.get(v)!==b)return false;as.set(v,b);return true}
  for(const l of assumptions)if(!add(l))return true;
  for(;;){let grew=false;for(const c0 of F){let c=norm(c0);if(c.some(l=>as.get(Math.abs(l))===(l>0)))continue;
   const pending=c.filter(l=>!as.has(Math.abs(l)));if(!pending.length)return true;
   if(pending.length===1){if(!add(pending[0]))return true;grew=true}
  }if(!grew)return false}
 }
 const rup=(F,C)=>up(F,C.map(l=>-l));
 const rat=(F,C,p)=>C.includes(p)&&F.filter(D=>D.includes(-p)).every(D=>{
  const R=norm([...C.filter(l=>l!==p),...D.filter(l=>l!==-p)]);
  return R.some(l=>R.includes(-l))||rup(F,R)
 });
 start("RUP acceptance versus full truth-table model preservation");
 for(let mask=0;mask<512;mask++){const F=clauses.filter((_,i)=>mask>>i&1),M=models(F);
  for(const C of clauses){group.cases++;const m=models([...F,C]);const ok=rup(F,C);
   check(!ok||equal(M,m));check(C.length!==0||!ok||M.length===0);
  }
 }
 start("RAT pivot-resolvent acceptance versus truth-table satisfiability and model repair");
 for(let mask=0;mask<512;mask++){const F=clauses.filter((_,i)=>mask>>i&1),M=models(F);
  for(const C of clauses)for(const p of C){group.cases++;const m=models([...F,C]),ok=rat(F,C,p);
   check(!ok||Boolean(M.length)===Boolean(m.length));
   for(const a of M){const repaired=C.some(l=>val(l,a))?a:(a^(1<<(Math.abs(p)-1)));check(!ok||m.includes(repaired))}
  }
 }
 start("Deletion occurrence semantics and satisfiability weakening");
 for(let mask=0;mask<512;mask++){const F=clauses.filter((_,i)=>mask>>i&1);
  for(let idx=0;idx<F.length;idx++){group.cases++;let before=[...F,F[idx]],after=before.slice();after.splice(idx,1);
   check(equal(models(before),models(after)));check(after.filter(c=>c===F[idx]).length===1);
   const weaker=F.filter((_,i)=>i!==idx);check(models(F).every(m=>models(weaker).includes(m)))
  }
 }
 start("Proof sequence, endpoint binding, scope and resource refusal");
 const F=[[1,2],[1,-2],[-1,2],[-1,-2]];
 function verify(F,steps,{budget=Infinity,expected=F,format="RUP"}={}){
  if(!equal(F,expected))return "BINDING_REJECTED";
  let A=F.slice(),finalEmpty=false,n=0;
  for(const {op,c} of steps){if(++n>budget)return "UNKNOWN_BUDGET";
   if(!Array.isArray(c)||c.some(l=>![-2,-1,1,2].includes(l)))return "MALFORMED";
   if(op==="delete"){if(format!=="RAT")return "UNSUPPORTED";let i=A.findIndex(d=>equal(norm(c),norm(d)));if(i<0)return "INVALID";A.splice(i,1);finalEmpty=false}
   else if(op==="add"&&(rup(A,c)||(format==="RAT"&&c.length&&rat(A,c,c[0])))){A.push(c);finalEmpty=c.length===0}
   else return "INVALID";
  }return finalEmpty?"VERIFIED_UNSAT":"INCOMPLETE"
 }
 const add=c=>({op:"add",c}),del=c=>({op:"delete",c});
 const proof=[add([1]),add([])];const samples=[
  [F,proof,{},"VERIFIED_UNSAT"],[F,proof,{budget:1},"UNKNOWN_BUDGET"],
  [F,[add([1])],{},"INCOMPLETE"],[F,[add([1]),add([]),add([1])],{},"INCOMPLETE"],
  [[],[add([])],{},"INVALID"],[F,proof,{expected:[]},"BINDING_REJECTED"],
  [F,[add([3])],{},"MALFORMED"],[F,[del([1,2])],{},"UNSUPPORTED"],
  [F,[del([1]),add([])],{format:"RAT"},"INVALID"],
  [[...F,[1,2]],[del([2,1]),...proof],{format:"RAT"},"VERIFIED_UNSAT"],
  [F,[],{},"INCOMPLETE"]
 ];for(const [f,s,o,w] of samples){group.cases++;check(verify(f,s,o)===w)}
 group.cases++;check(rat([], [1],1));check(!rup([], [1]));check(models([]).length===4&&models([[1]]).length===2);
 group.cases++;check(!rup(F,[]));check(models(F).length===0); // invalid shortcut need not mean SAT
 start("Exact radius certificate vs breadth-first distance, directed three-vertex graphs");
 const edges=[];for(let u=0;u<3;u++)for(let v=0;v<3;v++)if(u!==v)edges.push([u,v]);
 const adj=mask=>edges.filter((_,i)=>mask>>i&1);
 function dist(E,r){let d=[-1,-1,-1];d[r]=0;let q=[r];for(let i=0;i<q.length;i++)for(const [u,v] of E)if(u===q[i]&&d[v]<0){d[v]=d[u]+1;q.push(v)}return d}
 function cert(E,r,k,d){
  if(d[r]!==0||d.some((n,i)=>i!==r&&n!==-1&&(n<1||n>k)))return false;
  for(let v=0;v<3;v++)if(v!==r&&d[v]>=0&&!E.some(([u,w])=>w===v&&d[u]>=0&&d[v]===d[u]+1))return false;
  return E.every(([u,v])=>d[u]<0||d[u]>=k||(d[v]>=0&&d[v]<=d[u]+1))
 }
 for(let mask=0;mask<64;mask++)for(let r=0;r<3;r++)for(let k=0;k<3;k++){
  const E=adj(mask),d0=dist(E,r).map(x=>x>k?-1:x);
  for(let t=0;t<64;t++){let d=[(t&3)-1,((t>>2)&3)-1,((t>>4)&3)-1];group.cases++;check(cert(E,r,k,d)===equal(d,d0))}
 }
 start("Inductive cover vs exact reachability and goal-free exclusion");
 for(let mask=0;mask<64;mask++){let E=adj(mask);
  for(let I=0;I<8;I++){let reach=0;for(let r=0;r<3;r++)if(I>>r&1)dist(E,r).forEach((d,v)=>{if(d>=0)reach|=1<<v});
   for(let X=0;X<8;X++){let closed=sub(I,X)&&E.every(([u,v])=>!(X>>u&1)||(X>>v&1));
    group.cases++;check(!closed||sub(reach,X));check((closed&&sub(X,reach))===(X===reach));
    for(let G=0;G<8;G++)check(!(closed&&!(X&G))||!(reach&G));
   }
  }
 }
 start("Directional model coverage and premise transfer on four valuations");
 for(let S=0;S<16;S++)for(let T=0;T<16;T++){group.cases++;
  check(!(sub(S,T)&&T===0)||S===0);check(!(sub(T,S)&&T!==0)||S!==0)
  for(let P=0;P<16;P++)check(!(sub(S,T)&&sub(T,P))||sub(S,P));
 }
 start("Quantifier-order, local consistency, transport and aggregate limits");
 group.cases++;const H=[[true,false],[false,true]];check(H[0][0]&&H[1][1]);check(!H.some(h=>h.every(Boolean)));
 group.cases++;const pairs=[[0,1],[1,0]];check([0,1].every(x=>pairs.some(p=>p[0]===x)&&pairs.some(p=>p[1]===x)));check(![0,1].some(a=>[0,1].some(b=>[0,1].some(c=>a!==b&&b!==c&&c!==a))));
 group.cases++;const before=[[0,1],[0,2],[1,3],[2,3]],after=before.filter(([u,v])=>u!==1||v!==3);
 function fourDist(E){let d=[0,-1,-1,-1],q=[0];for(let i=0;i<q.length;i++)for(const [u,v] of E)if(u===q[i]&&d[v]<0){d[v]=d[u]+1;q.push(v)}return d}
 check(equal(fourDist(before),fourDist(after)));check(before.some(([u,v])=>u===1&&v===3)&&!after.some(([u,v])=>u===1&&v===3));
 group.cases++;check([8,8,8].every(x=>x<=10));check([8,8,8].reduce((a,b)=>a+b,0)>10);
 group.cases++;check(!sub(0b0111,0b0001));check(sub(0b0001,0b0111)); // direction matters
 return {groups:results,total_cases:results.reduce((a,g)=>a+g.cases,0),total_assertions:results.reduce((a,g)=>a+g.assertions,0)};
}
if(typeof module!=="undefined"&&require.main===module)console.log(JSON.stringify(run(),null,2));
