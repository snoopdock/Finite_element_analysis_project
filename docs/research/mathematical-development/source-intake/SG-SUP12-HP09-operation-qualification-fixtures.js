
const graph=(v,e=[])=>({v,e});const empty=graph([]);
const ids=g=>[...g.v,...g.e.map(x=>x[0])], inc=g=>Object.fromEntries(ids(g).map(x=>[x,x]));
const edge=(g,id)=>g.e.find(e=>e[0]===id);
const T=p=>({p,op:"T"}), not=c=>({p:c.p,op:"not",c}), or=(p,cs)=>({p,op:"or",cs}), and=(p,cs)=>not(or(p,cs.map(not)));
const ex=(p,q,c=T(q),a=inc(p))=>({p,op:"ex",q,c,a});
function* embeddings(p,g,f={}){
 const x={...f}, used=new Set(Object.values(f));if(used.size!==Object.keys(f).length)return;
 function* visit(i){
 const all=ids(p);if(i===all.length){yield {...x};return}
 const k=all[i],pe=edge(p,k), candidates=pe?g.e.filter(e=>e[1]===x[pe[1]]&&e[2]===x[pe[2]]).map(e=>e[0]):g.v;
 if(k in x){if(candidates.includes(x[k]))yield* visit(i+1);return}
 for(const h of candidates)if(!used.has(h)){x[k]=h;used.add(h);yield* visit(i+1);used.delete(h);delete x[k]}
 }yield* visit(0);
}
function val(c,g,m={}){
 if(c.op==="T")return true;if(c.op==="not")return !val(c.c,g,m);if(c.op==="or")return c.cs.some(x=>val(x,g,m));
 const seed=Object.fromEntries(ids(c.p).map(k=>[c.a[k],m[k]]));for(const q of embeddings(c.q,g,seed))if(val(c.c,g,q))return true;return false;
}
function witnesses(c,g,m){let result=[];const seed=Object.fromEntries(ids(c.p).map(k=>[c.a[k],m[k]]));for(const q of embeddings(c.q,g,seed))if(val(c.c,g,q))result.push(q);return result;}
let freshCounter=0;
function overlaps(P,B,C,p,a){
 let answer=[], fixed=Object.fromEntries(ids(P).map(k=>[a[k],p[k]]));
 function go(i,r,used,V,E){
 let all=ids(C);if(i===all.length){answer.push({g:graph(V,E),r,b:inc(B)});return}
 const k=all[i],ce=edge(C,k),cand=ce?B.e.filter(e=>e[1]===r[ce[1]]&&e[2]===r[ce[2]]).map(e=>e[0]):B.v;
 if(k in fixed){let x=fixed[k];if(cand.includes(x)&&!used.includes(x))go(i+1,{...r,[k]:x},[...used,x],V,E);return}
 for(const x of cand)if(!used.includes(x))go(i+1,{...r,[k]:x},[...used,x],V,E);
 let x="fresh"+(freshCounter++);go(i+1,{...r,[k]:x},[...used,x],ce?V:[...V,x],ce?[...E,[x,r[ce[1]],r[ce[2]]]]:E);
 }go(0,{},[],B.v,B.e);return answer;
}
function shift(c,B,p){
 if(c.op==="T")return T(B);if(c.op==="not")return not(shift(c.c,B,p));if(c.op==="or")return or(B,c.cs.map(x=>shift(x,B,p)));
 return or(B,overlaps(c.p,B,c.q,p,c.a).map(({g,r,b})=>ex(B,g,shift(c.c,g,r),b)));
}
function sub(g,keep){return graph(g.v.filter(x=>keep.has(x)),g.e.filter(x=>keep.has(x[0])))}
function valid(g){return g.e.every(e=>g.v.includes(e[1])&&g.v.includes(e[2]));}
function reversePattern(rule,X){
 let del=new Set(ids(rule.R).filter(x=>!ids(rule.K).includes(x))),z=sub(X,new Set(ids(X).filter(x=>!del.has(x))));if(!valid(z))return null;
 let addV=rule.L.v.filter(x=>!rule.K.v.includes(x)),addE=rule.L.e.filter(x=>!edge(rule.K,x[0]));
 if([...addV,...addE.map(e=>e[0])].some(x=>ids(z).includes(x)))throw Error("fixture naming");
 let Y=graph([...z.v,...addV],[...z.e,...addE]);if(!valid(Y))throw Error("invalid derived");
 return {L:Y,K:z,R:X};
}
function left(rule,c){
 if(c.op==="T")return T(rule.L);if(c.op==="not")return not(left(rule,c.c));if(c.op==="or")return or(rule.L,c.cs.map(x=>left(rule,x)));
 let d=reversePattern(rule,c.q);if(!d)return not(T(rule.L));
 return ex(rule.L,d.L,left(d,c.c));
}
function apply(rule,G,m){
 let remove=new Set(ids(rule.L).filter(x=>!ids(rule.K).includes(x)).map(x=>m[x]));
 let Z=sub(G,new Set(ids(G).filter(x=>!remove.has(x))));if(!valid(Z))return null;
 let n={};for(const k of ids(rule.K))n[k]=m[k];for(const k of ids(rule.R))if(!(k in n))n[k]="new"+k;
 let H=graph([...Z.v,...rule.R.v.filter(k=>!(rule.K.v.includes(k))).map(k=>n[k])],[...Z.e,...rule.R.e.filter(e=>!edge(rule.K,e[0])).map(e=>[n[e[0]],n[e[1]],n[e[2]]])]);
 if(!valid(H))throw Error("host invalid");return {H,n,track:Object.fromEntries(ids(Z).map(x=>[x,x]))};
}
const v=graph(["a"]), w=graph(["a","b"]), l=graph(["a"],[["loop","a","a"]]), e=graph(["a","b"],[["p","a","b"]]), two=graph(["a","b"],[["p","a","b"],["q","a","b"]]);
const cv=ex(empty,v), cl=ex(v,l), ce=ex(v,e), ct=ex(e,two), nested=ex(v,e,not(ct)), allLoop=not(ex(empty,v,not(cl)));
const cases=[{c:cv,B:w},{c:allLoop,B:l},{c:ce,B:w},{c:nested,B:w},{c:ct,B:two},{c:ex(empty,e,not(ct)),B:l},{c:or(v,[cl,ce]),B:e}];
const rules=[{L:v,K:v,R:l},{L:l,K:v,R:v},{L:w,K:w,R:e},{L:e,K:w,R:w},{L:v,K:empty,R:empty},{L:empty,K:empty,R:v}];
const posts=[
 [not(ex(l,graph(["a","b"],[["loop","a","a"],["p","a","b"]]))),ex(l,graph(["a"],[["loop","a","a"],["p","a","a"]]))],
 [cl,ce,nested,or(v,[not(T(v)),cl])],
 [ct,not(ct),ex(e,graph(["a","b","c"],[["p","a","b"],["z","b","c"]]))],
 [ex(w,e),ex(w,two),not(ex(w,e))],
 [cv,allLoop,ex(empty,l),not(cv)],
 [cl,ce,not(ce),nested]
];
// Renaming condition identifiers conflicting with L-deleted objects is needed for edge deletion fixtures.
posts[1]=[ex(v,graph(["a"],[["z","a","a"]])),ce,nested];
posts[3]=[ex(w,graph(["a","b"],[["z","a","b"]])),ex(w,graph(["a","b"],[["z","a","b"],["q","a","b"]])),not(ex(w,graph(["a","b"],[["z","a","b"]])) )];
posts[4]=[ex(empty,graph(["b"])),not(ex(empty,graph(["b"]),not(ex(graph(["b"]),graph(["b"],[["z","b","b"]]))))),ex(empty,graph(["b"],[["z","b","b"]]))];
let hosts=[];for(let n=0;n<=2;n++){let vv=Array.from({length:n},(_,i)=>"h"+i),ee=[];for(let s of vv)for(let t of vv)for(let k=0;k<2;k++)ee.push(["he"+ee.length,s,t]);for(let mask=0;mask<2**ee.length;mask++)hosts.push(graph(vv,ee.filter((_,i)=>mask>>i&1)))}
let counts={hosts:hosts.length,shift:0,shiftWitnessCount:0,left:0,leftWitnessCount:0,validDerivations:0,invalidMatches:0,wlp:0,wp:0,ledger:0,zeroChurn:0};
function check(x,msg){if(!x)throw Error(msg)}
for(let {c,B} of cases){let sh=shift(c,B,inc(c.p));for(let G of hosts)for(let u of embeddings(B,G)){let orig=Object.fromEntries(ids(c.p).map(x=>[x,u[x]]));check(val(sh,G,u)===val(c,G,orig),"shift");counts.shift++;if(c.op==="ex"){let total=sh.cs.reduce((n,x)=>n+witnesses(x,G,u).length,0);check(total===witnesses(c,G,orig).length,"count overlap");counts.shiftWitnessCount++}}}
for(let i=0;i<rules.length;i++){let r=rules[i],cs=posts[i],ls=cs.map(c=>left(r,c));
 for(let G of hosts){let ms=[...embeddings(r.L,G)],good=ms.map(m=>apply(r,G,m));for(let k=0;k<ms.length;k++){let tr=good[k];if(!tr){counts.invalidMatches++;continue}counts.validDerivations++;for(let j=0;j<cs.length;j++){check(val(ls[j],G,ms[k])===val(cs[j],tr.H,tr.n),"left "+i+" "+j);counts.left++;if(cs[j].op==="ex"){let before=ls[j].op==="ex"?witnesses(ls[j],G,ms[k]).length:0;let after=witnesses(cs[j],tr.H,tr.n).length;check(before===after,"left witness count");counts.leftWitnessCount++}}}
 for(let j=0;j<cs.length;j++){let actual=good.every(t=>!t||val(cs[j],t.H,t.n));let compiled=ms.every((m,k)=>!good[k]||val(ls[j],G,m));check(actual===compiled,"wlp");counts.wlp++;check((actual&&good.some(Boolean))===(compiled&&good.some(Boolean)),"wp");counts.wp++}
 }}
// Count actual failing node occurrences for "every node has a loop" and every successful derivation.
for(let r of rules)for(let G of hosts)for(let m of embeddings(r.L,G)){let t=apply(r,G,m);if(!t)continue;let failures=g=>g.v.filter(v=>!g.e.some(e=>e[1]===v&&e[2]===v));let old=failures(G),now=failures(t.H),R=old.filter(v=>!(v in t.track)||!now.includes(t.track[v])),I=now.filter(v=>!old.some(u=>t.track[u]===v));check(now.length-old.length===I.length-R.length,"ledger");counts.ledger++;if(R.length&&I.length&&R.length===I.length)counts.zeroChurn++}
const churnRule={L:v,K:empty,R:graph(["b"])},churnG=graph(["h0"]),churn=apply(churnRule,churnG,{a:"h0"});check(churn.H.v.length===1&&Object.keys(churn.track).length===0&&churn.H.v[0]!=="h0","zero-net churn fixture");counts.explicitChurn=1;
console.log(JSON.stringify(counts,null,2));
