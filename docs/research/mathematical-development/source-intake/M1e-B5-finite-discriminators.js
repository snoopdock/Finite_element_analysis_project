"use strict";
// M1e-B5 detached mathematical checks, no repository imports.
function run(){
 let results=[],g;const start=name=>{g={name,cases:0,assertions:0,passed:0};results.push(g)};
 const ck=x=>{g.assertions++;if(!x)throw Error(g.name+" case "+g.cases+" assertion "+g.assertions);g.passed++};
 const eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y),sum=a=>a.reduce((s,x)=>s+x,0),dot=(a,b)=>sum(a.map((x,i)=>x*b[i]));
 const intervals=[];for(let l=0;l<=2;l++)for(let u=l;u<=2;u++)intervals.push([l,u]);
 const vecs=b=>{let v=[];for(let x=b[0][0];x<=b[0][1];x++)for(let y=b[1][0];y<=b[1][1];y++)v.push([x,y]);return v};
 const dom=(a,b)=>a.every((x,i)=>x>=b[i])&&a.some((x,i)=>x>b[i]);
 start("Rectangular interval Pareto and fixed weighted sum vs full discrete realization");
 for(const a of intervals)for(const b of intervals)for(const c of intervals)for(const d of intervals){
  g.cases++;const A=[a,b],B=[c,d],av=vecs(A),bv=vecs(B);
  ck((A.every((x,i)=>x[0]>=B[i][1])&&A.some((x,i)=>x[0]>B[i][1]))===av.every(x=>bv.every(y=>dom(x,y))));
  for(const w of [[1,0],[0,1],[1,1],[1,2],[2,1]]){
   const lows=dot(w,A.map(x=>x[0])),ups=dot(w,A.map(x=>x[1]));const v=av.map(x=>dot(w,x));
   ck(lows===Math.min(...v)&&ups===Math.max(...v));
   ck((lows>dot(w,B.map(x=>x[1])))===av.every(x=>bv.every(y=>dot(w,x)>dot(w,y))));
  }
 }
 start("Shared-scenario correlation and weight-polytope sensitivity");
 for(let a=0;a<3;a++)for(let b=0;b<3;b++)for(let c=0;c<3;c++)for(let d=0;d<3;d++){
  g.cases++;const diff=[a-c,b-d],scores=[0,1,2,3,4].map(t=>t*diff[0]+(4-t)*diff[1]);
  ck((Math.min(4*diff[0],4*diff[1])>0)===scores.every(x=>x>0));
  ck((Math.min(4*diff[0],4*diff[1])===Math.min(...scores)));
 }
 g.cases++;const correlated=[[1,0],[2,1],[3,2]];ck(correlated.every(([a,b])=>a>b));ck(Math.min(...correlated.map(x=>x[0]))<=Math.max(...correlated.map(x=>x[1])));
 g.cases++;ck(dot([3,1],[3,0])>dot([3,1],[0,3]));ck(dot([1,3],[3,0])<dot([1,3],[0,3]));ck(!dom([3,0],[0,3])&&!dom([0,3],[3,0]));
 start("Hard feasibility, finite penalty bound and incomplete candidate search");
 for(let a=0;a<3;a++)for(let b=0;b<3;b++)for(let c=0;c<3;c++)for(let mask=1;mask<8;mask++){
  g.cases++;let v=[a,b,c],f=v.map((_,i)=>Boolean(mask>>i&1));let M=Math.max(...v)-Math.min(...v)+1;let p=v.map((x,i)=>x-(f[i]?0:M)),best=Math.max(...p);
  ck(p.every((x,i)=>x!==best||f[i]));
  ck(Math.max(...v.filter((_,i)=>f[i]))===best);
 }
 function choose(A,complete){let feasible=A.filter(a=>a.h==="PASS"&&a.v!==null);
  if(!complete)return {status:"INCOMPLETE",selected:null};
  if(A.some(a=>a.h==="UNKNOWN"||(a.h==="PASS"&&a.v===null)))return {status:"REVIEW",selected:null};
  if(!feasible.length)return {status:"NO_ADMISSIBLE",selected:null};
  let m=Math.max(...feasible.map(a=>a.v)),w=feasible.filter(a=>a.v===m);
  return w.length===1?{status:"SELECTED",selected:w[0].id}:{status:"INCOMPARABLE",selected:null};
 }
 for(const [A,complete,status,id] of [
  [[{id:"a",h:"FAIL",v:100},{id:"b",h:"PASS",v:1}],true,"SELECTED","b"],
  [[{id:"a",h:"UNKNOWN",v:100},{id:"b",h:"PASS",v:1}],true,"REVIEW",null],
  [[{id:"a",h:"PASS",v:null}],true,"REVIEW",null],
  [[{id:"a",h:"PASS",v:1}],false,"INCOMPLETE",null],
  [[],true,"NO_ADMISSIBLE",null],[[],false,"INCOMPLETE",null],
  [[{id:"a",h:"PASS",v:1},{id:"b",h:"PASS",v:1}],true,"INCOMPARABLE",null]
 ]){g.cases++;ck(eq(choose(A,complete),{status,selected:id}))}
 start("Three-event joint-domain interval vs independent atomic mass enumeration, denominator four");
 const profiles=new Set();function enumerate(xs,left){if(xs.length===7){const x=[...xs,left];let a=0,b=0,c=0,u=0,v=0,w=0;for(let k=0;k<8;k++){if(k&1)a+=x[k];if(k&2)b+=x[k];if(k&4)c+=x[k];if((k&3)===3)u+=x[k];if((k&5)===5)v+=x[k];if((k&6)===6)w+=x[k]}profiles.add([a,b,c,u,v,w].join(","));return}for(let k=0;k<=left;k++)enumerate([...xs,k],left-k)}enumerate([],4);
 let pair=0,joint=0;
 const fr=(a,b,u)=>Math.max(0,a+b-4)<=u&&u<=Math.min(a,b);
 for(let a=0;a<=4;a++)for(let b=0;b<=4;b++)for(let c=0;c<=4;c++)for(let u=0;u<=4;u++)for(let v=0;v<=4;v++)for(let w=0;w<=4;w++){
  g.cases++;let lo=Math.max(0,u+v-a,u+w-b,v+w-c),hi=Math.min(u,v,w,4-a-b-c+u+v+w);
  let exact=lo<=hi;ck(exact===profiles.has([a,b,c,u,v,w].join(",")));
  if(fr(a,b,u)&&fr(a,c,v)&&fr(b,c,w))pair++;if(exact)joint++;
  if(exact){let t=lo;let atom=[4-a-b-c+u+v+w-t,a-u-v+t,b-u-w+t,u-t,c-v-w+t,v-t,w-t,t];ck(atom.every(x=>x>=0)&&sum(atom)===4)}
 }
 g.cases++;ck(pair===417);ck(joint===329);ck(pair-joint===88);
 start("Finite-population count moments, exhaustive uniform subsets");
 for(let N=2;N<=9;N++)for(let K=1;K<N;K++)for(let n=0;n<=N;n++){
  let xs=[];for(let mask=0;mask<1<<N;mask++){let count=0,y=0;for(let i=0;i<N;i++)if(mask>>i&1){count++;if(i<K)y++}if(count===n)xs.push(y)}
  g.cases++;let L=xs.length,s=sum(xs),s2=sum(xs.map(x=>x*x));ck(s*N===L*n*K);
  ck((s2*L-s*s)*N*N*(N-1)===L*L*n*K*(N-K)*(N-n));
 }
 start("Proper-score loss decomposition and positive affine criterion normalization");
 for(let p=0;p<=10;p++)for(let q=0;q<=10;q++){
  g.cases++;const loss=p*(10-q)**2+(10-p)*q*q;ck(loss===10*(p*(10-p)+(q-p)**2));ck(loss>=10*p*(10-p));ck((loss===10*p*(10-p))===(p===q));
 }
 for(let x=0;x<=4;x++)for(let m=1;m<=4;m++)for(let t=-3;t<=3;t++){g.cases++;let norm=(v,l,u,dir)=>dir===1?(v-l)/(u-l):(u-v)/(u-l);ck(norm(x,0,4,1)===norm(m*x+t,t,4*m+t,1));ck(norm(x,0,4,-1)===norm(m*x+t,t,4*m+t,-1))}
 start("Dependence, marginal nonidentification, score aggregation and ordinal scale");
 g.cases++;ck(3*8*8*2+8**3===896);ck(800<896);
 const parity=[...Array(8)].map((_,k)=>((k&1)+((k>>1)&1)+((k>>2)&1))%2);
 const P=parity.map(x=>x?1:3),Q=parity.map(x=>x?3:1);
 function marg(x,mask){return sum(x.filter((_,k)=>(k&mask)===mask))}
 g.cases++;ck(sum(P)===16&&sum(Q)===16);for(const m of [1,2,4,3,5,6])ck(marg(P,m)===marg(Q,m));ck(P[7]!==Q[7]);
 g.cases++;ck(800+1>500);ck(800*1<99*100);
 g.cases++;ck(2/4===4/8);ck(Math.abs((4-8*.25)/Math.sqrt(8*.25*.75)-Math.sqrt(2)*(2-4*.25)/Math.sqrt(4*.25*.75))<1e-12);
 g.cases++;ck(2/2>1/2);ck((1+3)/(2+8)!==(1/2+3/8)/2);
 g.cases++;ck(dot([1,1],[2,0])<dot([1,1],[1,2]));ck(dot([1,1],[4,0])>dot([1,1],[1,2])); // strictly increasing recoding 0,1,2 -> 0,1,4 of first criterion only
 start("Remediation composition, scenario decision and authority boundaries");
 g.cases++;ck(2+1<=3);ck(2+1+1>3);
 const U=[[9,0],[5,5],[0,8]],best=[9,8],prob=[.9,.1];
 g.cases++;const expected=U.map(x=>dot(x,prob)),regret=U.map(x=>Math.max(...x.map((y,i)=>best[i]-y)));ck(expected.indexOf(Math.max(...expected))===0);ck(regret.indexOf(Math.min(...regret))===1);
 for(const selected of [false,true])for(const approval of [false,true])for(const current of [false,true])for(const compose of [false,true])for(const verified of [false,true]){
  g.cases++;const apply=selected&&approval&&current&&compose,completed=apply&&verified;
  ck(!apply||approval);ck(!completed||apply);ck(!completed||verified);ck(current||!apply);
 }
 return {groups:results,total_cases:sum(results.map(x=>x.cases)),total_assertions:sum(results.map(x=>x.assertions))};
}
if(typeof module!=="undefined"&&require.main===module)console.log(JSON.stringify(run(),null,2));
