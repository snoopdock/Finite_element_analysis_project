"use strict";
// M1e-B6 detached finite discriminators; no repository imports.
function run(){
 const groups=[];let g;function start(name){g={name,cases:0,assertions:0,passed:0};groups.push(g)}
 function ck(x){g.assertions++;if(!x)throw Error(g.name+" case "+g.cases+" assertion "+g.assertions);g.passed++}
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);const vs=n=>Array.from({length:n},(_,i)=>i);
 const edgeList=(n,m,loops=true)=>{let a=[],k=0;for(let u=0;u<n;u++)for(let v=0;v<n;v++)if(loops||u!==v){if(m>>k&1)a.push([u,v]);k++}return a};
 const closure=(n,E,reflex=true)=>{let R=vs(n).map(u=>vs(n).map(v=>reflex&&u===v));for(const [u,v] of E)R[u][v]=true;for(let k=0;k<n;k++)for(let i=0;i<n;i++)for(let j=0;j<n;j++)R[i][j]=R[i][j]||(R[i][k]&&R[k][j]);return R};
 const canon=B=>B.map(b=>b.slice().sort((a,b)=>a-b)).sort((a,b)=>a[0]-b[0]);
 function parts(R){let B=[];for(let u=0;u<R.length;u++){if(!B.some(b=>b.includes(u)))B.push(vs(R.length).filter(v=>R[u][v]&&R[v][u]))}return B}
 function dfsScc(n,E){let seen=new Set(),fin=[];const a=vs(n).map(u=>E.filter(e=>e[0]===u).map(e=>e[1])),b=vs(n).map(v=>E.filter(e=>e[1]===v).map(e=>e[0]));
  for(let r=0;r<n;r++)if(!seen.has(r)){seen.add(r);let stack=[[r,0]];
   while(stack.length){let f=stack.at(-1),u=f[0];ck(new Set(stack.map(x=>x[0])).size===stack.length&&seen.size===fin.length+stack.length);
    if(f[1]===a[u].length){fin.push(u);stack.pop()}else{let v=a[u][f[1]++];if(!seen.has(v)){seen.add(v);stack.push([v,0])}}}}
  seen.clear();let B=[];for(const r of fin.slice().reverse())if(!seen.has(r)){let st=[r],p=[];seen.add(r);while(st.length){let u=st.pop();p.push(u);for(let v of b[u])if(!seen.has(v)){seen.add(v);st.push(v)}}B.push(p)}return {B,fin}
 }
 function partitions(n){let out=[];function go(k,p){if(k===n){out.push(p.map(x=>x.slice()));return}for(let i=0;i<p.length;i++){p[i].push(k);go(k+1,p);p[i].pop()}p.push([k]);go(k+1,p);p.pop()}go(0,[]);return out}
 function checkPartition(n,E,P){
  let flat=P.flat();if(P.some(b=>!b.length)||flat.length!==n||new Set(flat).size!==n||flat.some(x=>!vs(n).includes(x)))return false;
  const reach=(r,B,rev)=>{let S=new Set([r]),q=[r];for(let i=0;i<q.length;i++)for(let [u,v] of E){if(rev)[u,v]=[v,u];if(u===q[i]&&B.includes(v)&&!S.has(v)){S.add(v);q.push(v)}}return S.size===B.length};
  if(P.some(b=>!reach(b[0],b,false)||!reach(b[0],b,true)))return false;
  let A=E.map(([u,v])=>[P.findIndex(b=>b.includes(u)),P.findIndex(b=>b.includes(v))]).filter(([u,v])=>u!==v);
  let live=new Set(vs(P.length));while(live.size){let x=[...live].find(v=>!A.some(([u,w])=>w===v&&live.has(u)));if(x===undefined)return false;live.delete(x)}return true
 }
 start("SCC: iterative DFS stable-state invariants and exact partition/quotient vs reflexive closure");
 for(let n=0;n<=3;n++)for(let m=0;m<2**(n*n);m++){let E=edgeList(n,m),R=closure(n,E),B=parts(R);g.cases++;
  let d=dfsScc(n,E),rank=d.fin.map((_,i)=>i);ck(eq(canon(d.B),canon(B)));ck(new Set(d.fin).size===n);
  let f=v=>d.fin.indexOf(v);for(const [u,v] of E){let x=B.find(b=>b.includes(u)),y=B.find(b=>b.includes(v));if(x!==y){ck(Math.max(...x.map(f))>Math.max(...y.map(f)));ck(d.B.findIndex(b=>b.includes(u))<d.B.findIndex(b=>b.includes(v)))}}
  const pos=closure(n,E,false);for(let b of B)ck((b.length>1||E.some(([u,v])=>u===b[0]&&v===b[0]))===b.some(v=>pos[v][v]));
  for(const p of partitions(n))ck(checkPartition(n,E,p)===eq(canon(p),canon(B)));
  if(n){ck(!checkPartition(n,E,[...B,[]]));ck(!checkPartition(n,E,[...B,[0]]));ck(!checkPartition(n,E,[...B,[n]]))}
 }
 start("Single support insertion merge and deletion restriction vs clean SCC rebuild");
 for(let n=1;n<=3;n++)for(let m=0;m<2**(n*n);m++){let E=edgeList(n,m),R=closure(n,E),B=parts(R),idx=u=>B.findIndex(b=>b.includes(u)),D=closure(B.length,E.map(([u,v])=>[idx(u),idx(v)]));
  for(let u=0;u<n;u++)for(let v=0;v<n;v++){g.cases++;
   let x=idx(u),y=idx(v),present=E.some(e=>e[0]===u&&e[1]===v),next=present?E.filter(e=>!(e[0]===u&&e[1]===v)):[...E,[u,v]],expected=parts(closure(n,next));let p;
   if(!present){let merge=vs(B.length).filter(z=>D[y][z]&&D[z][x]);p=x===y||!D[y][x]?B:[...B.filter((_,i)=>!merge.includes(i)),merge.flatMap(i=>B[i])]}
   else if(x!==y)p=B;else{let block=B[x],loc=next.filter(([a,b])=>block.includes(a)&&block.includes(b)).map(([a,b])=>[block.indexOf(a),block.indexOf(b)]);p=[...B.filter((_,i)=>i!==x),...parts(closure(block.length,loc)).map(c=>c.map(i=>block[i]))]}
   ck(eq(canon(p),canon(expected)));
   if(!present){let S=closure(n,next);ck(R.every((row,i)=>row.every((r,j)=>!r||S[i][j])))}
  }
 }
 start("BFS bounded prefix distances, full radius and eligibility monotonicity vs simple-path oracle");
 function oracle(n,E,r){let out=vs(n).map(()=>Infinity);function go(p){let u=p.at(-1);out[u]=Math.min(out[u],p.length-1);for(let [a,b] of E)if(a===u&&!p.includes(b))go([...p,b])}go([r]);return out}
 function bfs(n,E,r,D){let q=[r],d=vs(n).map(()=>Infinity);d[r]=0;let ev=[];for(let i=0;i<q.length;i++){let u=q[i];if(d[u]>=D)continue;for(let [a,b] of E)if(a===u){if(!Number.isFinite(d[b])){d[b]=d[u]+1;q.push(b)}ev.push({u,b,d:d.slice()})}}return {d,ev,q}}
 for(let n=1;n<=3;n++)for(let m=0;m<2**(n*n);m++){let E=edgeList(n,m);
  for(let r=0;r<n;r++)for(let dir=0;dir<3;dir++){let A=dir===0?E:dir===1?E.map(([u,v])=>[v,u]):[...E,...E.filter(([u,v])=>u!==v).map(([u,v])=>[v,u])];let exact=oracle(n,A,r);
   for(let D=0;D<n;D++){g.cases++;let b=bfs(n,A,r,D);ck(b.d.every((x,v)=>x===(exact[v]<=D?exact[v]:Infinity)));ck(b.q.length<=n);ck(b.ev.length<=A.length);
    for(const ev of b.ev)ck(ev.d.every((x,v)=>!Number.isFinite(x)||x===exact[v]));
   }
  }
  for(let u=0;u<n;u++)for(let v=0;v<n;v++)if(!E.some(e=>e[0]===u&&e[1]===v)){g.cases++;for(let r=0;r<n;r++){let p=oracle(n,E,r),q=oracle(n,[...E,[u,v]],r);ck(q.every((x,i)=>x<=p[i]))}}
 }
 start("Simple path through-intermediate compatibility, occurrence and cycle witnesses");
 function paths(E,s,t){let out=[];function go(p){if(p.at(-1)===t){out.push(p);return}for(const [u,v] of E)if(u===p.at(-1)&&!p.includes(v))go([...p,v])}go([s]);return out}
 for(let m=0;m<4096;m++){let E=edgeList(4,m,false);let p=paths(E,0,1),q=paths(E,1,2),z=paths(E,0,2).filter(x=>x.includes(1));g.cases++;
  let join=p.flatMap(a=>q.filter(b=>a.filter(v=>b.includes(v)).length===1).map(b=>[...a,...b.slice(1)]));ck(eq(join.map(x=>x.join(",")).sort(),z.map(x=>x.join(",")).sort()));ck(join.length<=p.length*q.length)
 }
 for(let k=1;k<=8;k++){g.cases++;let E=[];for(let i=0;i<k;i++){let u=3*i,v=3*i+3;for(const mid of [u+1,u+2])E.push([u,mid],[mid,v])}let t=3*k;let forward=paths(E,0,t);ck(forward.length===2**k);let F=[...E,[t,0]];ck(forward.every(p=>new Set(p).size===p.length&&F.some(e=>e[0]===p.at(-1)&&e[1]===p[0])));ck(closure(3*k+1,F,false)[0][0])}
 g.cases++;let E=[[0,1],[1,2],[2,0]],P=parts(closure(3,E));ck(P.length===1);ck(!closure(3,[[0,1]])[1][0]);
 g.cases++;let A=[[0,1],[0,1],[1,1]];let incidence=A.length+A.filter(([u,v])=>u!==v).length;ck(incidence===5);ck(parts(closure(2,A)).length===2);
 g.cases++;ck([true,false].some(b=>b)&&[true,false].some(b=>!b)&&![true,false].some(b=>b&&!b)); // individually satisfiable but jointly impossible
 for(let m=0;m<512;m++){let E=edgeList(3,m),R=closure(3,E),C=closure(3,E,false);for(let S=0;S<8;S++){g.cases++;let counts=vs(3).map(v=>vs(3).filter(u=>(S>>u&1)&&R[u][v]).length);ck(counts.reduce((a,b)=>a+b,0)===vs(3).filter(u=>S>>u&1).reduce((a,u)=>a+R[u].filter(Boolean).length,0))}
  if(!vs(3).some(u=>C[u][u]))for(let u=0;u<3;u++)for(let v=0;v<3;v++)if(u!==v){g.cases++;let D=closure(3,[...E,[u,v]],false);ck(!vs(3).some(x=>D[x][x])===!R[v][u])}
 }
 g.cases++;ck(!closure(2,[[0,1]],false)[0][0]&&!closure(2,[[1,0]],false)[1][1]&&closure(2,[[0,1],[1,0]],false)[0][0]);
 start("Finite raw transition termination and single Büchi acceptance vs bounded walk oracle");
 for(let n=1;n<=3;n++)for(let m=0;m<2**(n*n);m++){let E=edgeList(n,m),R=closure(n,E),C=closure(n,E,false);
  for(let r=0;r<n;r++){g.cases++;let live=vs(n).filter(v=>R[r][v]),cyc=live.some(v=>C[v][v]);let cur=new Set([r]);for(let k=0;k<n;k++)cur=new Set(E.filter(([u,v])=>cur.has(u)).map(e=>e[1]));ck(cyc===(cur.size>0));
   for(let mask=0;mask<2**n;mask++){let accept=live.some(v=>(mask>>v&1)&&C[v][v]);let witness=false;
    for(let v of live)if(mask>>v&1){let S=new Set([v]);for(let t=1;t<=n;t++){S=new Set(E.filter(([u,w])=>S.has(u)).map(e=>e[1]));if(S.has(v))witness=true}}
    ck(accept===witness)
   }
  }
 }
 start("Unguarded monic occurrence rewrites: independent residuals and finite family composition");
 // Four initial vertices; four possible labelled directed edge occurrences incl. parallel.
 const baseEdges=[[0,0,1,"A"],[1,0,1,"A"],[2,1,2,"A"],[3,2,3,"A"]];
 function gen(G){let out=[];for(const [id,u,v,l] of G.E)if(l==="A"&&u!==v)for(const type of ["replace","extend","subdivide","delete_source"]){
  if(type==="delete_source"&&G.E.some(([j,a,b])=>j!==id&&(a===u||b===u)))continue;
  const Dv=type==="delete_source"?[u]:[],De=type==="extend"?[]:[id];out.push({id,u,v,type,Dv,De,Mv:[u,v],Me:[id]})}return out}
 function indep(a,b){return !a.Dv.some(x=>b.Mv.includes(x))&&!b.Dv.some(x=>a.Mv.includes(x))&&!a.De.some(x=>b.Me.includes(x))&&!b.De.some(x=>a.Me.includes(x))}
 function apply(G,a,k){if(!gen(G).some(x=>x.id===a.id&&x.type===a.type))return null;let V=G.V.filter(v=>!a.Dv.includes(v)),E=G.E.filter(e=>!a.De.includes(e[0]));let ev=100+3*k,vert=100+k;
  if(a.type==="replace"||a.type==="extend")E.push([ev,a.u,a.v,"B"]);
  if(a.type==="subdivide"){V.push(vert);E.push([ev,a.u,vert,"A"],[ev+1,vert,a.v,"A"])}
  return {V:V.sort((a,b)=>a-b),E:E.sort((a,b)=>a[0]-b[0])}}
 function perms(a){return a.length===0?[[]]:a.flatMap((x,i)=>perms(a.filter((_,j)=>i!==j)).map(p=>[x,...p]))}
 for(let m=0;m<16;m++){let G={V:[0,1,2,3],E:baseEdges.filter((_,i)=>m>>i&1)},A=gen(G);
  for(let i=0;i<A.length;i++)for(let j=i+1;j<A.length;j++)for(let k=j;k<A.length;k++){let I=k===j?[i,j]:[i,j,k];if(!I.every((x,h)=>I.slice(h+1).every(y=>indep(A[x],A[y]))))continue;
   g.cases++;let outputs=[];for(let order of perms(I)){let H=G;for(let z of order){H=apply(H,A[z],z);ck(H!==null);ck(H.E.every(e=>H.V.includes(e[1])&&H.V.includes(e[2])))}outputs.push(H)}
   ck(outputs.every(H=>eq(H,outputs[0])));let H=outputs[0];ck(H.V.length===G.V.length+I.reduce((s,z)=>s+(A[z].type==="subdivide"?1:0)-A[z].Dv.length,0));
   ck(H.E.length===G.E.length+I.reduce((s,z)=>s+(A[z].type==="subdivide"?2:A[z].type==="delete_source"?0:1)-A[z].De.length,0))
  }
 }
 g.cases++;let G={V:[0,1],E:[[0,0,1,"A"],[1,0,1,"A"]]},pair=gen(G).filter(x=>x.type==="replace"),a=apply(G,pair[0],0),b=apply(G,pair[1],1),c=apply(a,pair[1],1);ck(indep(...pair));ck(a.E.some(e=>e[3]==="A")&&b.E.some(e=>e[3]==="A")&&!c.E.some(e=>e[3]==="A"));
 start("Exponential state/occurrence counts, rank and neutral-cycle distinctions");
 for(let k=0;k<=8;k++){g.cases++;let S=new Set([0]),q=[0];for(let i=0;i<q.length;i++)for(let b=0;b<k;b++)if(!(q[i]>>b&1)){let v=q[i]|1<<b;if(!S.has(v)){S.add(v);q.push(v)}}ck(S.size===2**k)}
 for(let n=1;n<=12;n++){g.cases++;let m=1,total=1;for(let i=1;i<n;i++){m*=2;total+=m}ck(total===2**n-1)}
 for(let x=0;x<=4;x++)for(let y=0;y<=4;y++){g.cases++;let raw=[];if(2*x<=4)raw.push([2*x,y]);if(2*y<=4)raw.push([x,2*y]);ck((x>0&&y>0)===raw.every(([a,b])=>8-a-b<8-x-y));}
 g.cases++;let f=x=>((x&1)<<1)|((x&2)>>1);ck(vs(4).every(a=>vs(4).every(b=>(a&b)!==a||(f(a)&f(b))===f(a))));ck(f(1)===2&&f(2)===1);
 g.cases++;let raw=[],total=[[0,0]];ck(!closure(1,raw,false)[0][0]&&closure(1,total,false)[0][0]);
 return {groups,total_cases:groups.reduce((a,x)=>a+x.cases,0),total_assertions:groups.reduce((a,x)=>a+x.assertions,0)}
}
if(typeof module!=="undefined"&&require.main===module)console.log(JSON.stringify(run(),null,2));
