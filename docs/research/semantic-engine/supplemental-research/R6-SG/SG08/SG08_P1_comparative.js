"use strict";
function sg08(){
"use strict";
const counts=Object.fromEntries(Array.from({length:12},(_,i)=>["F"+String(i+1).padStart(2,"0"),0]));
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b), ck=(f,p)=>{if(!p)throw Error(f+" failed at "+counts[f]);counts[f]++}, subsets=a=>Array.from({length:2**a.length},(_,m)=>a.filter((_,i)=>m&(1<<i))), seq=(a,b)=>a.flatMap(x=>b.map(y=>[x,y]));
const A=(terms,rs)=>({terms:[...terms],edges:rs.map(([id,p,args,origin])=>{if(args.length!==2)throw Error("UNSUPPORTED_ARITY");return [id,p,args[0],args[1],origin]})});
const B=(terms,rs)=>({nodes:[...terms.map(t=>["t:"+t,"term",t]),...rs.map(([id,p,args,origin])=>["r:"+id,"record",p,origin,args.length])],slots:rs.flatMap(([id,p,args])=>args.map((t,i)=>["r:"+id,i,"t:"+t]))});
const decodeA=g=>g.edges.map(([id,p,x,y,o])=>[id,p,[x,y],o]);
const decodeB=g=>g.nodes.filter(n=>n[1]==="record").map(([key,_,p,o,k])=>{const s=g.slots.filter(e=>e[0]===key).sort((a,b)=>a[1]-b[1]);if(s.length!==k||s.some((e,i)=>e[1]!==i||!g.nodes.some(n=>n[0]===e[2]&&n[1]==="term")))throw Error("BAD_SLOTS");return [key.slice(2),p,s.map(e=>e[2].slice(2)),o]});
const C=(terms,rs)=>({regions:[{id:"root",parent:null,bind:[],neg:false,records:rs.map(r=>r[0])}],inc:B(terms,rs)});
const flatC=c=>{if(c.regions.length!==1||c.regions[0].bind.length||c.regions[0].neg)throw Error("UNSUPPORTED_SCOPE");return decodeB(c.inc)};
const throws=f=>{try{f();return false}catch(e){return true}};
const V=["0","1"], slots=seq(V,V).flatMap(([x,y])=>["A","B"].map(p=>[p,x,y]));
const hosts=subsets(slots).map(ss=>ss.map(([p,x,y],i)=>["e"+i,p,[x,y],"src:"+i]));
hosts.push([["e0","A",["0","1"],"s0"],["e1","A",["0","1"],"s1"]]);
const nodes=rs=>new Set(rs.flatMap(r=>r[2]));
const reach=(edges,s,t)=>{let q=edges.filter(e=>e[2]===s).map(e=>e[3]),seen=new Set();while(q.length){let x=q.shift();if(x===t)return true;if(seen.has(x))continue;seen.add(x);q.push(...edges.filter(e=>e[2]===x).map(e=>e[3]))}return false};
const closure=(pairs)=>{let R=new Set(pairs.map(p=>p.join(",")));for(let k of V)for(let i of V)for(let j of V)if(R.has(i+","+k)&&R.has(k+","+j))R.add(i+","+j);return R};
for(const rs of hosts){const a=A(V,rs),b=B(V,rs),c=C(V,rs);ck("F01",eq(decodeA(a),rs));ck("F01",eq(decodeB(b),rs));ck("F01",eq(flatC(c),rs));ck("F01",eq(A(V,decodeB(b)),a));ck("F01",b.nodes.length===V.length+rs.length&&b.slots.length===2*rs.length);
 const ar=a.edges.filter(e=>e[1]==="A"),cl=closure(rs.filter(r=>r[1]==="A").map(r=>r[2]));for(const [x,y] of seq(V,V)){ck("F01",reach(ar,x,y)===cl.has(x+","+y));const br=decodeB(b).filter(r=>r[1]==="A");ck("F01",reach(A(V,br).edges,x,y)===cl.has(x+","+y))}
}
const tr=[["t","R",["0","1","0"],"src"]];ck("F02",throws(()=>A(V,tr)));ck("F02",eq(decodeB(B(V,tr)),tr));const triples=V.flatMap(x=>seq(V,V).map(([y,z])=>[x,y,z]));const parity=n=>triples.filter(t=>t.reduce((s,x)=>s+Number(x),0)%2===n);const proj=(ts,i,j)=>[...new Set(ts.map(t=>t[i]+t[j]))].sort();for(const [i,j] of [[0,1],[0,2],[1,2]])ck("F02",eq(proj(parity(0),i,j),proj(parity(1),i,j)));ck("F02",!eq(parity(0),parity(1)));
const malformed=B(V,tr);malformed.slots[2][1]=1;ck("F02",throws(()=>decodeB(malformed)));
const qs=[[["A","x","x"]],[["A","x","y"],["B","y","x"]],[["A","x","y"],["A","y","z"],["A","z","x"]],[],[["B","x","y"],["B","x","y"]]];
const assignments=(vs)=>vs.reduce((acc,v)=>acc.flatMap(a=>V.map(x=>({...a,[v]:x}))),[{}]);
for(const rs of hosts){let g=B(V,rs);for(const q of qs){const vs=[...new Set(q.flatMap(a=>a.slice(1)))];let answers=assignments(vs).filter(a=>q.every(([p,x,y])=>rs.some(r=>r[1]===p&&r[2][0]===a[x]&&r[2][1]===a[y])));let witness=0;for(const a of assignments(vs)){let options=q.map(([p,x,y])=>g.nodes.filter(n=>n[1]==="record"&&n[2]===p&&g.slots.some(s=>s[0]===n[0]&&s[1]===0&&s[2]==="t:"+a[x])&&g.slots.some(s=>s[0]===n[0]&&s[1]===1&&s[2]==="t:"+a[y])));if(options.every(o=>o.length))witness++}ck("F03",witness===answers.length)}}
const unary=subsets(V);for(const P of unary)for(const Q of unary){const existsBoth=V.some(x=>P.includes(x)&&Q.includes(x)),separate=P.length>0&&Q.length>0;ck("F04",!existsBoth||separate);const nested=V.some(x=>P.includes(x)&&!Q.includes(x)),oracle=P.filter(x=>!Q.includes(x)).length>0;ck("F04",nested===oracle);ck("F04",(!existsBoth)===V.every(x=>!P.includes(x)||!Q.includes(x)))}
ck("F04",["0"].length>0&&["1"].length>0&&!V.some(x=>x==="0"&&x==="1"));const c=C(V,[]);c.regions.push({id:"cut",parent:"root",bind:["x"],neg:true,records:[]});ck("F04",throws(()=>flatC(c)));
for(const names of assignments(["a","b"])){ck("F05",(names.a===names.b)===(new Set([names.a,names.b]).size===1));for(const P of unary){ck("F05",names.a!==names.b||P.includes(names.a)===P.includes(names.b))}}
ck("F05",assignments(["a","b"]).some(a=>a.a===a.b));ck("F05",assignments(["a","b"]).some(a=>a.a!==a.b));
const U=["C","A","B"], rules=[{b:["C"],h:["A","B"]}];
const sat=(f,rr)=>{let s=new Set(f);for(let n=0;n<=U.length;n++){let before=s.size;for(const r of rr)if(r.b.every(x=>s.has(x)))for(const x of r.h)s.add(x);if(before===s.size)return [...s].sort()}throw Error("budget")};
const safe=f=>f.includes("A")===f.includes("B"), split=[{b:["C"],h:["A"]},{b:["C"],h:["B"]}];
for(const f of subsets(U)){ck("F06",eq(sat(f,rules),sat(f,split)));const closed=subsets(U).filter(s=>f.every(x=>s.includes(x))&&rules.every(r=>!r.b.every(x=>s.includes(x))||r.h.every(x=>s.includes(x))));const inter=U.filter(x=>closed.every(s=>s.includes(x))).sort();ck("F06",eq(sat(f,rules),inter))}
ck("F06",safe(["C","A","B"])&&!safe(["C","A"])&&!safe(["C","B"]));
const normRules=[{b:["A"],h:["B"]}], ev=[{b:["C"],h:["A"]}];
for(const f of subsets(U)){const L=x=>sat(x,normRules);const lc=L(f);for(const p of subsets(U).filter(p=>f.every(x=>p.includes(x))&&p.every(x=>lc.includes(x)))){ck("F07",eq(L(p),lc));for(const e of ev)if(e.b.every(x=>p.includes(x)))ck("F07",eq(L([...p,...e.h]),L([...lc,...e.h])))}}
const goal=x=>x.includes("B"), allStates=subsets(U).map(s=>s.sort());const succ=s=>ev.filter(e=>e.b.every(x=>s.includes(x))).map(e=>L2([...s,...e.h]));const L2=x=>sat(x,normRules);const R=(start)=>{let reached=[start],i=0;while(i<reached.length){for(const z of succ(reached[i++]))if(!reached.some(x=>eq(x,z)))reached.push(z)}return reached};
for(const f of subsets(U)){let start=L2(f),reached=R(start);const cover=allStates.filter(s=>eq(L2(s),s)&&!goal(s));const closedCover=cover.filter(s=>!R(s).some(goal));ck("F07",reached.some(goal)===!closedCover.some(s=>eq(s,start)));ck("F07",reached.every(s=>succ(s).every(z=>reached.some(t=>eq(t,z)))))}
const dag1=[["x"],["div",0,0]], dag2=[["x"],["x"],["div",0,1]];
const unfold=(g,i)=>g[i][0]==="x"?"x":[g[i][0],...g[i].slice(1).map(j=>unfold(g,j))];
const val=(t,x)=>t==="x"?x:t[0]==="div"?(val(t[2],x)===0?null:val(t[1],x)===null||val(t[2],x)===null?null:val(t[1],x)/val(t[2],x)):null;
const evalDag=(g,x)=>{let vals=[];for(const n of g){let y=n[0]==="x"?x:vals[n[1]],z=n[0]==="x"?null:vals[n[2]];vals.push(n[0]==="x"?x:y===null||z===null||z===0?null:y/z)}return vals.at(-1)};
for(const x of [-2,-1,0,1,2])for(const g of [dag1,dag2])ck("F08",evalDag(g,x)===val(unfold(g,g.length-1),x));ck("F08",evalDag(dag1,0)===null);ck("F08",eq(unfold(dag1,1),unfold(dag2,2)));
const shared=[["a"],["g",0,0]],unshared=[["a"],["a"],["g",0,1]];
const un=(g,i)=>g[i].length===1?g[i][0]:[g[i][0],...g[i].slice(1).map(j=>un(g,j))];
ck("F09",eq(un(shared,1),un(unshared,2)));ck("F09",shared[1][1]===shared[1][2]&&unshared[2][1]!==unshared[2][2]);const rewrite=(g,i)=>g.map((n,j)=>j===i?["b"]:n);ck("F09",eq(un(rewrite(shared,0),1),["g","b","b"]));ck("F09",eq(un(rewrite(unshared,0),2),["g","b","a"]));ck("F09",eq(un(rewrite(unshared,1),2),["g","a","b"]));
const rulesD=["replace","delete_source","extend","subdivide"];
const ordered=(v)=>v.slice().sort(), canonB=g=>({nodes:g.nodes.slice().sort((x,y)=>x[0].localeCompare(y[0])),slots:g.slots.slice().sort((x,y)=>x[0].localeCompare(y[0])||x[1]-y[1])});
let app=0,refused=0;
for(const rs of hosts){for(const r of rs.filter(r=>r[1]==="A"&&r[2][0]!==r[2][1]))for(const name of rulesD){let [id,p,[u,v]]=r;let admiss=name!=="delete_source"||rs.every(e=>e[0]===id||!e[2].includes(u));let b=B(V,rs);let removed=new Set(name==="extend"?[]:["r:"+id]);if(name==="delete_source")removed.add("t:"+u);let slotsRemoved=b.slots.filter(s=>removed.has(s[0]));let bAdmiss=b.slots.every(s=>!removed.has(s[2])||slotsRemoved.includes(s));ck("F10",admiss===bAdmiss);if(!admiss){refused++;continue}app++;
let ts=name==="delete_source"?V.filter(x=>x!==u):name==="subdivide"?[...V,"new"]:V;let fresh=name==="replace"||name==="extend"?[["fresh0","B",[u,v],"event"]]:name==="subdivide"?[["fresh0","A",[u,"new"],"event"],["fresh1","A",["new",v],"event"]]:[];
let out=rs.filter(e=>name==="extend"||e[0]!==id).concat(fresh);let ctx={nodes:b.nodes.filter(n=>!removed.has(n[0])),slots:b.slots.filter(s=>!slotsRemoved.includes(s))};let added=B(name==="subdivide"?["new"]:[],fresh);let bout={nodes:ctx.nodes.concat(added.nodes),slots:ctx.slots.concat(added.slots)};ck("F10",eq(canonB(bout),canonB(B(ts,out))));ck("F10",eq(decodeB(bout),out));ck("F10",ctx.nodes.every(n=>bout.nodes.some(z=>eq(z,n)))&&ctx.slots.every(s=>bout.slots.some(z=>eq(s,z))))}}
const signs=(es,scope,version)=>[es.some(e=>e[0]===scope&&e[1]===version&&e[2]==="+"),es.some(e=>e[0]===scope&&e[1]===version&&e[2]==="-")];
const evs=[["s","v","+","o1"],["s","v","-","o2"],["other","v","+","o3"],["s","old","-","o4"]];for(const e of subsets(evs)){let b=signs(e,"s","v");ck("F11",b[0]===e.includes(evs[0])&&b[1]===e.includes(evs[1]));ck("F11",eq(signs(e.concat([evs[2],evs[3]]),"s","v"),b))}
const receipts=[["p","r1"],["p","r2"]],one=[["p","r1"]];const facts=rows=>[...new Set(rows.map(r=>r[0]))];ck("F11",eq(facts(receipts),facts(one)));ck("F11",!eq(facts(receipts.filter(r=>r[1]!=="r1")),facts(one.filter(r=>r[1]!=="r1"))));
const status=(supported,budget,witness,complete)=>!supported?"UNSUPPORTED":budget?"UNKNOWN_BUDGET":witness?"WITNESS":complete?"NO_WITNESS":"UNKNOWN_COVERAGE";
ck("F11",status(true,true,false,false)==="UNKNOWN_BUDGET");ck("F11",status(true,false,false,false)==="UNKNOWN_COVERAGE");ck("F11",status(false,false,false,true)==="UNSUPPORTED");ck("F11",status(true,false,false,true)==="NO_WITNESS");
const X=[0,1,2,3], bits=subsets(X), maps=Array.from({length:16},(_,m)=>X.map((_,i)=>(m>>i)&1));for(const t of maps)for(const o of maps){const fiber=X.every(i=>X.every(j=>t[i]!==t[j]||o[i]===o[j]));const factors=Array.from({length:4},(_,m)=>[m&1,(m>>1)&1]).filter(d=>X.every(i=>d[t[i]]===o[i]));ck("F12",fiber===(factors.length>0))}
const edges=[["a","b"],["c","d"]],q=x=>x==="b"||x==="c"?"bc":x;ck("F12",edges.some(([x,y])=>q(x)==="a"&&q(y)==="bc")&&edges.some(([x,y])=>q(x)==="bc"&&q(y)==="d"));ck("F12",!edges.some(([x,y])=>x==="a"&&edges.some(([z,w])=>z===y&&w==="d")));
return {profile:"SG08-P1-PORTFOLIO-v0",status:"PASS",counts,total:Object.values(counts).reduce((a,b)=>a+b,0),hosts:hosts.length,dpo:{admitted:app,refused},limits:{families:12,principalFamilies:3,terms:2,hostEdges:8,dpoTemplates:4,termVertices:3,groundAtoms:3,scopeDepth:1},notes:["Dependent assertions; no universal proof from counts","B decoder exact on generated image and selected malformed slots, not generic raw parser","C root record codec; nested scope tested by finite formulas, not general C decoder","DPO incidence lift uses typed exact-image subgraphs and prescribed fresh IDs, not arbitrary graph matching","No external source authenticity or production adapter"]};
}
const r=sg08(); console.log(JSON.stringify(r,null,2));
