// MDP-M1e-B7: detached finite discriminators; no engine imports.
// Each group uses explicitly finite carriers and deterministic enumeration.
"use strict";
function run(){
 const groups=[]; let g;
 const group=name=>{g={name,cases:0,assertions:0,passed:0};groups.push(g)};
 const ck=(test,why)=>{g.assertions++;if(!test)throw Error(g.name+": "+why);g.passed++};
 const D=n=>Array.from({length:n},(_,i)=>i), has=(m,i)=>!!(m&(1<<i));
 const tuples=(n,k)=>k===0?[[]]:D(n).flatMap(x=>tuples(n,k-1).map(t=>[x,...t]));
 const pop=x=>D(32).filter(i=>has(x,i)).length;
 group("Indexed sections, function graph cardinalities, empty domains");
 for(let n=0;n<=3;n++)for(let m=0;m<=3;m++){
  let total=0,partial=0,serial=0;
  for(let mask=0;mask<2**(n*m);mask++){
   g.cases++; const pairs=D(n).flatMap(x=>D(m).filter(y=>has(mask,x*m+y)).map(y=>[x,y]));
   const columns=D(m).map(y=>new Set(pairs.filter(t=>t[1]===y).map(t=>t[0])));
   for(let x of D(n))for(let y of D(m))ck(columns[y].has(x)===has(mask,x*m+y),"section inverse");
   const counts=D(n).map(x=>pairs.filter(t=>t[0]===x).length);
   const p=counts.every(c=>c<=1),s=counts.every(c=>c>=1);
   const rowm=D(n).map(x=>(mask>>(x*m))&((1<<m)-1));
   ck(p===rowm.every(r=>(r&(r-1))===0),"partial oracle");
   ck(s===rowm.every(r=>r!==0),"serial oracle");
   total+=p&&s;partial+=p;serial+=s;
  }
  ck(total===m**n,"total function count");ck(partial===(m+1)**n,"partial count");ck(serial===(2**m-1)**n,"serial count");
 }
 group("Joint ternary evidence versus pairwise projections and role permutations");
 const ts=tuples(2,3), prs=[[0,1],[0,2],[1,2]], buckets=new Map();
 for(let mask=0;mask<256;mask++){
  g.cases++;let r=ts.filter((t,i)=>has(mask,i)), projections=prs.map(([a,b])=>new Set(r.map(t=>2*t[a]+t[b])));
  const key=projections.map(s=>[...s].sort().join("")).join("|");
  const join=ts.filter(t=>prs.every(([a,b],i)=>projections[i].has(2*t[a]+t[b])));
  ck(r.every(t=>join.includes(t)),"join overapprox");
  for(let t of ts)ck(join.includes(t)===prs.every(([a,b])=>r.some(u=>u[a]===t[a]&&u[b]===t[b])),"independent join oracle");
  (buckets.get(key)||buckets.set(key,[]).get(key)).push(mask);
 }
 const parity=ts.map((t,i)=>[t.reduce((a,b)=>a+b,0)%2,i]);
 const even=parity.filter(x=>!x[0]).reduce((m,x)=>m|1<<x[1],0),odd=255^even;
 ck([...buckets.values()].some(b=>b.includes(even)&&b.includes(odd)),"same marginals disjoint parity");
 for(let a of D(4))for(let b of D(4))for(let c of D(4)){g.cases++;const intended=(b<a&&a<c)||(c<a&&a<b),printed=(a<b&&b<c)||(c<b&&b<a);ck(!(intended&&printed),"distinct middle roles");ck(intended===([b,a,c].sort((x,y)=>x-y)[1]===a&&new Set([a,b,c]).size===3),"strict middle oracle")}
 group("Quantifier order, common witnesses, polarity and vacuity");
 for(let n=0;n<=4;n++)for(let p=0;p<2**n;p++)for(let q=0;q<2**n;q++){
  g.cases++;const xs=D(n),joint=xs.some(x=>has(p,x)&&has(q,x)),split=xs.some(x=>has(p,x))&&xs.some(x=>has(q,x));
  ck(joint===!!(p&q),"joint oracle");ck(split===(!!p&&!!q),"split oracle");
  ck(!joint||split,"joint entails split");
  ck(xs.every(x=>!has(p,x)||has(q,x))===((p&~q)===0),"universal inclusion");
  ck(xs.every(x=>!has(p,x)||has(q,x))===!xs.some(x=>has(p,x)&&!has(q,x)),"duality");
  if((p&~q)===0)ck(xs.every(x=>has(q,x)||!has(p,x)),"contravariance");
  for(let depth=0;depth<4;depth++)for(let b of [false,true]){
   const ctx=v=>{for(let k=0;k<depth;k++)v=!(v&&b);return v};
   ck(!(joint&&!split),"premise");ck(depth%2===0?(!ctx(joint)||ctx(split)):(!ctx(split)||ctx(joint)),"polarity");
  }
 }
 for(let n=1;n<=3;n++)for(let m=0;m<=3;m++)for(let r=0;r<2**(n*m);r++){
  g.cases++;let rows=D(n).map(x=>D(m).filter(y=>has(r,x*m+y)));
  const one=rows.some(row=>row.length===m),each=D(m).every(y=>rows.some(row=>row.includes(y)));
  ck(!one||each,"common model implies per-target witness");
  ck(each===D(m).every(y=>D(n).some(x=>has(r,x*m+y))),"transpose oracle");
 }
 ck(![ [0],[1] ].some(r=>r.length===2)&&[0,1].every(y=>[[0],[1]].some(r=>r.includes(y))),"strict quantifier order");
 group("Nested variable binding, boundary equivalence and capture");
 for(let n=1;n<=3;n++)for(let r=0;r<2**(n*n);r++)for(let p=0;p<2**n;p++){
  g.cases++;let xs=D(n),rel=(a,b)=>has(r,a*n+b);
  const proper=xs.some(x=>has(p,x)&&!xs.some(y=>rel(x,y)));
  const fresh=xs.some(z=>has(p,z)&&xs.every(w=>!rel(z,w)));
  ck(proper===fresh,"fresh alpha rename");
  const captured=xs.some(x=>has(p,x)&&!xs.some(z=>rel(z,z)));
  const properOracle=xs.filter(x=>has(p,x)).some(x=>((r>>(x*n))&((1<<n)-1))===0);
  ck(proper===properOracle,"row oracle");
  ck(captured===(p!==0&&xs.every(x=>!has(r,x*n+x))),"capture oracle");
 }
 ck(!([0,1].some(x=>x===0&&![0,1].some(y=>x===0&&y===1))),"proper countermodel");
 ck([0,1].some(x=>x===0&&![0,1].some(y=>y===0&&y===1)),"captured countermodel");
 for(let n=1;n<=4;n++)for(let p=0;p<2**n;p++)for(let q=0;q<2**n;q++){
  g.cases++;const xs=D(n),point=xs.every(x=>has(p,x)===has(q,x));
  const allCtx=D(2**n).every(c=>xs.some(x=>has(c,x)&&has(p,x))===xs.some(x=>has(c,x)&&has(q,x)));
  ck(point===allCtx,"singleton contexts separate unequal boundary maps");
 }
 group("Nonempty model-family refinement and separate empty status");
 for(let n=1;n<=5;n++)for(let truth=0;truth<2**n;truth++)for(let family=1;family<2**n;family++){
  let f=D(n).filter(x=>has(family,x)), status=xs=>xs.length===0?"EMPTY":xs.every(x=>has(truth,x))?"T":xs.every(x=>!has(truth,x))?"F":"U";
  const old=status(f);
  ck(old===(family&truth?((family&~truth)?"U":"T"):"F"),"status bit oracle");
  for(let sub=family;sub;sub=(sub-1)&family){g.cases++;const now=status(D(n).filter(x=>has(sub,x)));ck(old==="U"||old===now,"definite refinement");}
  ck(status([])==="EMPTY","no vacuous assurance");
 }
 group("Guarded typed scope, empty binding and partial truth");
 for(let n=0;n<=3;n++)for(let b=0;b<=4;b++){
  g.cases++;const bindings=tuples(n,b);ck(bindings.length===n**b,"binding count");ck(new Set(bindings.map(t=>JSON.stringify(t))).size===bindings.length,"unique substitution");
  for(let t of bindings)ck(t.length===b&&t.every(x=>x>=0&&x<n),"typed binding");
 }
 for(let a of [false,true])for(let b of [false,true]){g.cases++;let material=a&&(!a||b),partial=a?b:undefined;ck(material===(a&&b),"Boolean normalization");ck((partial===undefined)===!a,"definedness");ck((partial===undefined?undefined:!partial)===(!a?undefined:!b),"strict negation");}
 // Same record/edge layout, different assertion roles; identical content cannot recover role.
 const acts=[{select:"P",assert:"Q"},{select:"Q",assert:"P"},{select:null,assert:"P,Q"}];
 ck(new Set(acts.map(()=>JSON.stringify(["P","Q"]))).size===1&&new Set(acts.map(a=>a.assert)).size===3,"role fiber");
 // Universal-top axiom changes empty-SG model: no map from query node to empty graph.
 ck([0].some(()=>true)&&[].length===0,"universal top requires witness despite no graph map");
 return {groups,total_cases:groups.reduce((a,b)=>a+b.cases,0),total_assertions:groups.reduce((a,b)=>a+b.assertions,0)};
}
if(typeof module!=="undefined"&&require.main===module)console.log(JSON.stringify(run(),null,2));
