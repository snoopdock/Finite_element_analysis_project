// Bounded discriminators; not independent qualification or native-backend tests.
function run(){
 const stats={},ck=(k,p)=>{stats[k]=(stats[k]||0)+1;if(!p)throw Error(k+" "+stats[k]);},xs=[0,1,2],edges=xs.flatMap(a=>xs.filter(b=>b!==a).map(b=>[a,b])),maskOf=(a,b)=>1<<edges.findIndex(([u,v])=>a===u&&b===v),has=(g,a,b)=>a!==b&&!!(g&maskOf(a,b)),pop=g=>edges.filter((_,i)=>g>>i&1).length;
 function bfs(n,adj,s){const d=Array(n).fill(Infinity),q=[s];d[s]=0;for(let u of q)for(let v=0;v<n;v++)if(adj(u,v)&&d[v]===Infinity){d[v]=d[u]+1;q.push(v)}return d;}
 const direct=(g,a,b)=>a===b?0:has(g,a,b)?1:xs.some(c=>c!==a&&c!==b&&has(g,a,c)&&has(g,c,b))?2:Infinity;
 const perms=[[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]],mutants={reference:(g,a,b)=>direct(g,a,b),edgeCount:(g,a,b)=>direct(g,a,b)+pop(g),symmetric:(g,a,b)=>bfs(3,(u,v)=>has(g,u,v)||has(g,v,u),a)[b],zero:()=>0,infinity:()=>Infinity};
 const matrix=Object.fromEntries(Object.keys(mutants).map(k=>[k,{nonincrease:0,reachability:0,absolute:0,renaming:0}]));
 let pairs=0,comparisons=0,absolute=0;
 for(let g=0;g<64;g++){
 for(let a of xs){const d=bfs(3,(u,v)=>has(g,u,v),a),iso=bfs(4,(u,v)=>u<3&&v<3&&has(g,u,v),a),blocked=bfs(3,()=>false,a);
 for(let b of xs){ck("exact",d[b]===direct(g,a,b));ck("isolated",d[b]===iso[b]);ck("emptyFilter",blocked[b]===(a===b?0:Infinity));if(a===b)continue;absolute++;
 for(const [k,f] of Object.entries(mutants))if(f(g,a,b)!==direct(g,a,b))matrix[k].absolute++;
 }ck("isolated",iso[3]===Infinity);
 }
 for(const p of perms){let h=0;for(let [u,v] of edges)if(has(g,u,v))h|=maskOf(p[u],p[v]);for(let a of xs)for(let b of xs)if(a!==b){ck("renaming",direct(g,a,b)===direct(h,p[a],p[b]));for(const [k,f] of Object.entries(mutants))if(f(g,a,b)!==f(h,p[a],p[b]))matrix[k].renaming++;}}
 for(let e=0;e<6;e++)if(!(g>>e&1)){const h=g|1<<e;pairs++;for(let a of xs)for(let b of xs)if(a!==b){comparisons++;const d=direct(g,a,b),d2=direct(h,a,b);ck("insertion",d2<=d);ck("insertion",!Number.isFinite(d)||Number.isFinite(d2));for(const [k,f] of Object.entries(mutants)){let v=f(g,a,b),w=f(h,a,b);if(w>v)matrix[k].nonincrease++;if(Number.isFinite(v)&&!Number.isFinite(w))matrix[k].reachability++;}}}
 // Separate excluded label mask, excluded edge insertions do not alter R support.
 for(let excluded=0;excluded<64;excluded++){for(let a of xs){const actual=bfs(3,(u,v)=>has(g,u,v),a),effective=bfs(3,(u,v)=>{const labels=[...(has(g,u,v)?["R"]:[]),...(has(excluded,u,v)?["S"]:[])];return labels.includes("R")},a);for(let b of xs)ck("excludedFilter",actual[b]===effective[b]);}}
 // Query Q(x,y)=edge(x,y); Q'(x,y,z)=edge(x,y)&edge(y,z), fixed projection x,y. Full assignment count may increase.
 const Q=edges.filter(([a,b])=>has(g,a,b)),full=Q.flatMap(([a,b])=>xs.filter(c=>has(g,b,c)).map(c=>[a,b,c])),projected=new Set(full.map(([a,b])=>a+","+b));ck("query", [...projected].every(k=>Q.some(([a,b])=>a+","+b===k)));ck("query",projected.size<=Q.length);
 }
 ck("counts",pairs===192&&comparisons===1152&&absolute===384);
 ck("counts",matrix.reference.nonincrease===0&&matrix.reference.absolute===0);ck("counts",matrix.edgeCount.nonincrease===552&&matrix.edgeCount.absolute===240);ck("counts",matrix.zero.absolute===384&&matrix.infinity.absolute===240);ck("counts",matrix.symmetric.absolute===126);
 // General Boolean relations on 3-element observation domain: implications, weakening, and composition with same-direction inclusions.
 const sub=(a,b)=>(a&b)===a;for(let a=0;a<8;a++)for(let b=0;b<8;b++)for(let c=0;c<8;c++){if(sub(a,b)&&sub(b,c))ck("composition",sub(a,c));if(sub(a,b)){ck("weakening",sub(a&c,b));ck("weakening",sub(a,b|c));}const r=a|b,unique=[...new Set(xs.filter(i=>a>>i&1).concat(xs.filter(i=>b>>i&1)))];ck("union",unique.length===xs.filter(i=>r>>i&1).length);}
 // Mutating alias and one-shot selector demonstrators.
 let shared={relations:["R"]},alias=shared;alias.relations=[];ck("inputControls",shared.relations.length===0);let fresh={relations:["R"]},copy={relations:[...fresh.relations]};copy.relations=[];ck("inputControls",fresh.relations.length===1);const iterator=["R"][Symbol.iterator]();ck("inputControls",[...iterator].length===1);ck("inputControls",[...iterator].length===0);
 return {stats,matrix,pairs,comparisons,absolute};
}
console.log(JSON.stringify(run(),null,2));
