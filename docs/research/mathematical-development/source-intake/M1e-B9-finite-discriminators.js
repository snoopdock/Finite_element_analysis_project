// Bounded finite discriminators; not independent proof qualification.
function run(){
 const stats={};const ck=(k,p)=>{stats[k]=(stats[k]||0)+1;if(!p)throw Error(k+" assertion "+stats[k]);}; const sub=(a,b)=>(a&b)===a;
 const maximal=f=>f.filter(a=>!f.some(b=>a!==b&&sub(a,b))),minimal=f=>f.filter(a=>!f.some(b=>a!==b&&sub(b,a)));
 const subsets=Array.from({length:8},(_,i)=>i),xs=[0,1,2];
 for(let g=0;g<512;g++){const edge=(a,b)=>!!(g&(1<<(3*a+b)));const atk=(s,b)=>xs.some(a=>(s&(1<<a))&&edge(a,b));const D=s=>xs.reduce((r,a)=>xs.every(b=>!edge(b,a)||atk(s,b))?r|1<<a:r,0);
 const dRef=s=>xs.reduce((r,a)=>{for(let b=0;b<3;b++){if(!edge(b,a))continue;let ok=false;for(let c=0;c<3;c++)if((s>>c&1)&&edge(c,b))ok=true;if(!ok)return r;}return r|(1<<a)},0);
 for(let s of subsets){ck("argumentation",D(s)===dRef(s));for(let t of subsets)if(sub(s,t))ck("argumentation",sub(D(s),D(t)));}
 const cf=s=>xs.every(a=>!(s>>a&1)||!atk(s,a));const adm=subsets.filter(s=>cf(s)&&sub(s,D(s)));const complete=adm.filter(s=>D(s)===s);let z=0;for(let i=0;i<4;i++){let q=D(z);if(q===z)break;z=q;}
 ck("argumentation",complete.includes(z));ck("argumentation",complete.every(s=>sub(z,s)));ck("argumentation",z===complete.reduce((a,b)=>a&b,7));ck("argumentation",maximal(adm).every(s=>complete.includes(s)));
 }
 for(let g=0;g<512;g++){const R=(a,b)=>!!(g&(1<<(3*a+b)));const B=p=>xs.reduce((s,a)=>xs.every(b=>!R(a,b)||(p>>b&1))?s|1<<a:s,0);const refl=xs.every(a=>R(a,a)),serial=xs.every(a=>xs.some(b=>R(a,b)));let trans=true,eucl=true;
 for(let a of xs)for(let b of xs)for(let c of xs){if(R(a,b)&&R(b,c)&&!R(a,c))trans=false;if(R(a,b)&&R(a,c)&&!R(b,c))eucl=false;}
 ck("modal",refl===subsets.every(p=>sub(B(p),p)));ck("modal",serial===subsets.every(p=>!(B(p)&B(7^p))));ck("modal",trans===subsets.every(p=>sub(B(p),B(B(p)))));ck("modal",eucl===subsets.every(p=>sub(7^B(p),B(7^B(p)))));
 }
 for(let family=0;family<256;family++){const f=subsets.filter(s=>family>>s&1);if(!f.every(a=>subsets.every(b=>!sub(a,b)||f.includes(b))))continue;const K=minimal(f),rem=maximal(subsets.filter(s=>!f.includes(s)));const hit=subsets.filter(d=>K.every(k=>!!(d&k)));for(let s of subsets){ck("kernels",f.includes(s)===K.some(k=>sub(k,s)));ck("kernels",f.includes(7^s)===!hit.includes(s));}ck("kernels",JSON.stringify(rem.slice().sort())===JSON.stringify(minimal(hit).map(d=>7^d).sort()));}
 const rules=[];for(let h=0;h<2;h++)for(let p=0;p<4;p++)for(let n=0;n<4;n++)if(!(p&n))rules.push({h:1<<h,p,n});
 function test(rs){for(let b=0;b<4;b++){const enabled=rs.filter(r=>!(r.n&b));let s=0;for(let q=0;q<3;q++)s=enabled.reduce((acc,r)=>sub(r.p,s)?acc|r.h:acc,s);const supported=enabled.reduce((acc,r)=>sub(r.p,b)?acc|r.h:acc,0)===b;const permutations=[[],[1],[2],[1,2],[2,1]];const rank=permutations.some(seq=>{let t=0;for(const h of seq){if(!enabled.some(r=>r.h===h&&sub(r.p,t)))return false;t|=h;}return t===b;});ck("signed", (s===b)===(supported&&rank));}}
 test([]);for(let i=0;i<rules.length;i++){test([rules[i]]);for(let j=i+1;j<rules.length;j++){test([rules[i],rules[j]]);for(let k=j+1;k<rules.length;k++)test([rules[i],rules[j],rules[k]]);}}
 for(let p=0;p<8;p++)for(let n=0;n<8;n++)if(!(p&n))for(let yes=0;yes<8;yes++)for(let no=0;no<8;no++)if(!(yes&no)){const c=subsets.filter(s=>sub(yes,s)&&!(s&no));const possible=c.some(s=>sub(p,s)&&!(s&n));const definite=c.every(s=>sub(p,s)&&!(s&n));ck("partial",possible===(!(p&no)&&!(n&yes)));ck("partial",definite===(sub(p,yes)&&sub(n,no)));}
 return stats;
}
console.log(JSON.stringify(run(),null,2));
