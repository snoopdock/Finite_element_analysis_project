// M1e-B13 detached finite checks; Node or V8; no backend runtime.
"use strict";
const stats={};function check(k,v){if(!v)throw Error(k);stats[k]=(stats[k]||0)+1}
const seq=(n,k)=>k===0?[[]]:seq(n,k-1).flatMap(a=>Array.from({length:n},(_,i)=>[...a,i]));
const range=n=>Array.from({length:n},(_,i)=>i);
const uniq=a=>new Set(a).size;
const sum=a=>a.reduce((x,y)=>x+y,0);
const prod=a=>a.reduce((x,y)=>x*y,1);
function fact(n){let a=1n;for(let i=2n;i<=BigInt(n);i++)a*=i;return a}
const choose=(n,k)=>fact(n)/(fact(k)*fact(n-k));
function parts(n){if(!n)return [[]];return parts(n-1).flatMap(p=>range((p.length?Math.max(...p)+1:0)+1).map(j=>[...p,j]))}
const key=a=>a.join(",");
const hist=(a,n)=>range(n).map(i=>a.filter(j=>i===j).length);
let words=range(7).flatMap(k=>seq(2,k)),classes=new Map();for(const a of words){const k=key(hist(a,2));classes.set(k,(classes.get(k)||0)+1)}
for(const [k,v] of classes){const h=k.split(",").map(Number);check("histogramFiber",BigInt(v)===fact(sum(h))/h.reduce((a,b)=>a*fact(b),1n))}
for(const a of words.filter(x=>x.length<=4))for(const b of words.filter(x=>x.length<=4))check("histogramConcat",key(hist([...a,...b],2))===key(hist(a,2).map((v,i)=>v+hist(b,2)[i])));
check("histOrderLoss",key(hist([0,1],2))===key(hist([1,0],2)));
let totalProfiles=0,totalCompatible=0,partialProfiles=0,partialCompatible=0;
for(const p of parts(3)){
 const r=Math.max(...p)+1,s=hist(p,r),tuples=seq(3,2),groups=seq(r,2).map(a=>tuples.map((t,i)=>key(t.map(j=>p[j]))===key(a)?i:-1).filter(i=>i>=0));
 let actual=0;for(const f of seq(3,9)){const ok=groups.every(g=>uniq(g.map(i=>p[f[i]]))===1);actual+=+ok;totalProfiles++}
 const expected=prod(groups.map(g=>sum(s.map(v=>v**g.length))));check("totalCompatible",actual===expected);totalCompatible+=actual;
 let pa=0;for(const f of seq(4,3)){const ok=range(r).every(b=>uniq(range(3).filter(i=>p[i]===b).map(i=>f[i]===3?-1:p[f[i]]))===1);pa+=+ok;partialProfiles++}
 check("partialCompatible",pa===prod(s.map(g=>1+sum(s.map(v=>v**g)))));partialCompatible+=pa;
}
let sdrProfiles=0;for(const masks of seq(8,3)){const maps=seq(3,3).filter(t=>t.every((v,i)=>masks[i]&(1<<v))),inj=maps.filter(t=>uniq(t)===3);
 check("unconstrainedFibers",maps.length===prod(masks.map(m=>range(3).filter(i=>m&(1<<i)).length)));
 const perm=sum(seq(3,3).filter(t=>uniq(t)===3).map(t=>prod(t.map((v,i)=>+(!!(masks[i]&(1<<v)))))));
 check("injectivePermanent",inj.length===perm);sdrProfiles++}
for(let k=0;k<=5;k++){const a=seq(2,k+1),full=a.flatMap(t=>seq(2,k).map(w=>[t,w]));check("chainCounts",a.length===2**(k+1)&&full.length===2**(2*k+1))}
check("chainBitLength",(2n**65n).toString(2).length===66&&(2n**129n).toString(2).length===130);
function dyck(n){let out=[];function go(s,l,r){if(l===n&&r===n){out.push(s);return}if(l<n)go(s+"(",l+1,r);if(r<l)go(s+")",l,r+1)}go("",0,0);return out}
function forest(s){const a=[],st=[a];for(const c of s){if(c==="("){const t=[];st.at(-1).push(t);st.push(t)}else st.pop()}return a}
const enc=f=>f.map(t=>"("+enc(t)+")").join("");
const val=f=>f.every(t=>!val(t));
const size=f=>sum(f.map(t=>1+size(t)));
function normalize(f){let a=f.map(t=>normalize(t)),b=[];for(const t of a){if(!t.length){if(!b.length)b=[[]]}else{check("doubleCutShape",t.length===1&&t[0].length===0)}}return b}
let forestCount=0,forestTrue=0;
for(let n=0;n<=8;n++){const fs=dyck(n);check("catalan",BigInt(fs.length)===choose(2*n,n)/BigInt(n+1));for(const s of fs){const f=forest(s),g=normalize(f);check("forestRoundtrip",enc(f)===s);check("forestValue",val(f)===val(g));check("forestSize",size(g)<=n&&size(g)<=1);forestCount++;forestTrue+=+val(f)}}
for(let n=1;n<=4;n++){let count=0;for(const a of seq(2,3*n))count++;check("monadicCount",count===2**(3*n))}
for(const a of seq(4,3))for(const b of seq(4,3)){const d=a.map((v,i)=>Math.max(v-b[i],0)),u=b.map((v,i)=>Math.max(v-a[i],0));check("multisetDelta",key(a.map((v,i)=>v-d[i]+u[i]))===key(b)&&d.every((v,i)=>v*u[i]===0))}
for(const d of range(8))for(const p of range(8))if((d&p)===d)for(const a of range(8))if((d&a)===d&&(a&p)===a){const c=x=>hist(range(3).map(i=>(x>>i)&1),2)[1];for(let k=0;k<=4;k++)check("thresholdBounds",c(d)<=c(a)&&c(a)<=c(p)&&(!(c(d)>=k)||c(a)>=k)&&(!(c(p)<k)||c(a)<k))}
let equalityProfiles=0;for(let n=1;n<=3;n++)for(const p of parts(3))for(const anchors of seq(n+1,3)){const r=Math.max(...p)+1;let conflict=false,free=0;for(let j=0;j<r;j++){const v=range(3).filter(i=>p[i]===j&&anchors[i]!==n).map(i=>anchors[i]);if(uniq(v)>1)conflict=true;if(!v.length)free++}
 const actual=seq(n,3).filter(a=>range(3).every(i=>(anchors[i]===n||a[i]===anchors[i])&&range(3).every(j=>p[i]!==p[j]||a[i]===a[j]))).length;
 check("equalityCount",actual===(conflict?0:n**free));equalityProfiles++}
const graphs=[{l:["g","f","a","f","a"],c:[[1,3],[2],[],[4],[]]},{l:["g","f","a","f"],c:[[1,3],[2],[],[2]]},{l:["g","f","a"],c:[[1,1],[2],[]]}];
function iso(a,b){const f=new Map(),g=new Map(),todo=[[0,0]];while(todo.length){const [x,y]=todo.pop();if(f.has(x)||g.has(y)){if(f.get(x)!==y||g.get(y)!==x)return false;continue}if(a.l[x]!==b.l[y]||a.c[x].length!==b.c[y].length)return false;f.set(x,y);g.set(y,x);a.c[x].forEach((z,i)=>todo.push([z,b.c[y][i]]))}return f.size===a.l.length&&g.size===b.l.length}
function brute(a,b){if(a.l.length!==b.l.length)return false;return seq(a.l.length,a.l.length).some(p=>p[0]===0&&uniq(p)===p.length&&p.every((y,x)=>a.l[x]===b.l[y]&&key(a.c[x].map(i=>p[i]))===key(b.c[y])))}
function relabel(a,p){const b={l:[],c:[]};p.forEach((y,x)=>{b.l[y]=a.l[x];b.c[y]=a.c[x].map(z=>p[z])});return b}
let variants=graphs.flatMap(a=>seq(a.l.length,a.l.length).filter(p=>p[0]===0&&uniq(p)===p.length).map(p=>relabel(a,p)));
for(const a of graphs)for(const b of variants)check("compactIso",iso(a,b)===brute(a,b));
const bell=[1,1,2,5,15,52,203];for(let k=0;k<=6;k++)check("bell",parts(k).length===bell[k]);
const share=parts(5).filter(p=>p[0]!==p[1]&&p[0]!==p[2]&&p[0]!==p[3]&&p[0]!==p[4]&&p[1]!==p[2]&&p[1]!==p[4]&&p[3]!==p[2]&&p[3]!==p[4]&&(p[1]!==p[3]||p[2]===p[4]));check("sharingThree",share.length===3);
function comp(n,k){if(k===1)return [[n]];return range(n+1).flatMap(i=>comp(n-i,k-1).map(a=>[i,...a]))}
for(let t=1;t<=6;t++)for(let e=0;e<=5;e++){check("starsBars",BigInt(comp(e,t).length)===choose(e+t-1,t-1));check("boundedMultigraph",BigInt(sum(range(e+1).map(i=>comp(i,t).length)))===choose(e+t,t))}
for(let a=0;a<=3;a++)for(let b=0;b<=3;b++)for(let k=0;k<=Math.min(a,b);k++)for(const f of seq(a,k).filter(t=>uniq(t)===k))for(const g of seq(b,k).filter(t=>uniq(t)===k)){
 const classes=range(a+b);for(let i=0;i<k;i++){let x=classes[f[i]],y=classes[a+g[i]];for(let j=0;j<classes.length;j++)if(classes[j]===y)classes[j]=x}
 check("monicPushoutCount",uniq(classes)===a+b-k)}
check("pushoutCountsInsufficient",uniq([0,0])!==2);
for(let t=-8;t<=8;t++)check("integerFiber",(2*t===t*t)===(t===0||t===2));
check("ringZeroDivisor",(2*4-4*4)%8===0&&4!==0&&4!==2);
for(let a=0;a<8;a++)for(let b=0;b<8;b++)for(let c=0;c<8;c++)if(a===b)check("extentCongruence",(a&c)===(b&c)&&(a|c)===(b|c)&&(a^7)===(b^7));
const a0={l:["g","a","a"],c:[[1,1,2],[],[]]},b0={l:["g","a","a"],c:[[1,2,2],[],[]]};
check("sameSizeNoniso",!iso(a0,b0)&&!brute(a0,b0));
check("renamedIso",iso(a0,relabel(a0,[0,2,1]))&&brute(a0,relabel(a0,[0,2,1])));
const targetLoops=[[0,0],[0,0]],hom=seq(1,2).filter(t=>targetLoops.some(e=>key(e)===key(t)));
check("matchRestriction",hom.length===1&&hom.filter(t=>uniq(t)===2).length===0);
check("occurrenceProjection",seq(2,2).length===4&&seq(2,2).filter(t=>uniq(t)===2).length===2);
const shared={l:["g","a"],c:[[1,1],[]]},isolated={l:["g","a","a"],c:[[1,2],[],[]]};
function unfold(a,v=0){return a.l[v]+(a.c[v].length?"("+a.c[v].map(x=>unfold(a,x)).join(",")+")":"")}
check("sameUnfoldedNotIso",unfold(shared)===unfold(isolated)&&!iso(shared,isolated));
const rewritten={l:["g","b"],c:[[1,1],[]]},one={l:["g","a","b"],c:[[1,2],[],[]]};
check("sharedRedex",unfold(rewritten)==="g(b,b)"&&unfold(one)==="g(a,b)");
const result={stats,total:sum(Object.values(stats)),words:words.length,histogramClasses:classes.size,totalProfiles,totalCompatible,partialProfiles,partialCompatible,sdrProfiles,forestCount,forestTrue,equalityProfiles,isoComparisons:graphs.length*variants.length};
if(typeof console!=="undefined")console.log(JSON.stringify(result,null,2));if(typeof returnResult==="function")returnResult(result);
