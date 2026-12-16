// MDP-M1e-B8: detached finite mathematical discriminators, no engine dependencies.
"use strict";
function run(){
 const groups=[];let g;
 const group=name=>{g={name,cases:0,assertions:0,passed:0};groups.push(g)};
 const ck=(ok,msg)=>{g.assertions++;if(!ok)throw Error(g.name+": "+msg);g.passed++};
 const D=n=>Array.from({length:n},(_,i)=>i),has=(m,i)=>!!(m&(1<<i)),pc=m=>D(16).filter(i=>has(m,i)).length;
 const sub=(a,b)=>(a&~b)===0, masks=n=>D(2**n);
 const products=(a,k)=>k===0?[[]]:a.flatMap(x=>products(a,k-1).map(t=>[x,...t]));
 group("Exact recovery, independent supplements and interval isomorphism");
 for(let n=0;n<=5;n++){let W=(1<<n)-1;
 for(let C of masks(n))for(let P of masks(n))if(sub(P,C)){
  let H=(W^C)|P,exact=[],ind=[];
  for(let S of masks(n)){g.cases++;const valid=(C&S)===P,interval=sub(P,S)&&sub(S,H);
   ck(valid===interval,"recovery interval");
   if(valid){exact.push(S);if(!sub(S,C)&&!sub(C,S))ind.push(S);
    ck(((C|S)&H)===S,"inverse on solutions");
    ck((C|S)===W?S===H:true,"unconnected uniqueness");
   }
  }
  ck(exact.length===2**pc(W^C),"count");
  ck(ind.length===(P!==C?2**pc(W^C)-1:0),"independent count");
  ck(exact.filter(S=>(C|S)===W).length===1,"weakest unique");
  for(let T of masks(n))if(sub(C,T))ck((C|(T&H))===T,"inverse on consequence interval");
 }}
 group("Partition-restricted recovery versus exhaustive expressible sets");
 // Canonical partitions via restricted growth strings, independent enumeration of saturated sets.
 function parts(n){let out=[];function go(a,k){if(a.length===n){out.push(a);return;}for(let x=0;x<=k;x++)go([...a,x],Math.max(k,x+1));}go([],0);return out;}
 for(let n=1;n<=4;n++)for(let labels of parts(n)){
  let W=(1<<n)-1, blocks=D(Math.max(...labels)+1).map(b=>D(n).reduce((m,i)=>labels[i]===b?m|1<<i:m,0));
  let grammar=masks(n).filter(S=>blocks.every(B=>!(S&B)||sub(B,S)));
  for(let C of masks(n))for(let P of masks(n))if(sub(P,C)){g.cases++;
   let bad=C&~P,feasible=blocks.every(B=>!(B&P)||!(B&bad)),solutions=grammar.filter(S=>(S&C)===P);
   ck(feasible===(solutions.length>0),"collision iff feasible");
   if(feasible){let lo=blocks.filter(B=>B&P).reduce((a,b)=>a|b,0),hi=blocks.filter(B=>!(B&bad)).reduce((a,b)=>a|b,0);
    ck(solutions.length===2**blocks.filter(B=>!(B&C)).length,"free block count");
    ck(grammar.every(S=>solutions.includes(S)===(sub(lo,S)&&sub(S,hi))),"saturated interval");
    ck(solutions.some(S=>(S|C)===W)===grammar.includes((W^C)|P),"unconnected expressibility");
   }
  }
 }
 group("Observation fibers and hitting sets for guaranteed discrimination");
 for(let n=1;n<=3;n++)for(let target of masks(n))for(let tests of products(masks(n),3))for(let J of masks(3)){
  g.cases++;let get=x=>tests.map((t,j)=>has(J,j)?Number(has(t,x)):"-").join(""), cells=new Map();
  for(let x of D(n)){let k=get(x);if(!cells.has(k))cells.set(k,new Set());cells.get(k).add(has(target,x));}
  let homogeneous=[...cells.values()].every(s=>s.size===1);
  let opposite=D(n).flatMap(x=>D(n).filter(y=>has(target,x)&&!has(target,y)).map(y=>[x,y]));
  let hits=opposite.every(([x,y])=>tests.some((t,j)=>has(J,j)&&has(t,x)!==has(t,y)));
  ck(homogeneous===hits,"fiber iff hitting set");
  ck(homogeneous===opposite.every(([x,y])=>get(x)!==get(y)),"pair separation oracle");
 }
 group("Supplement selection with nonvacuity; competing explanation witnesses");
 for(let A of masks(3))for(let B of masks(3))for(let tests of products(masks(3),2))for(let J of masks(2)){
  g.cases++;let ext=tests.reduce((m,t,j)=>has(J,j)?m&t:m,A);
  let good=A&B,bad=A&~B,hit=D(3).filter(x=>has(bad,x)).every(x=>tests.some((t,j)=>has(J,j)&&!has(t,x)));
  let witness=D(3).some(x=>has(good,x)&&tests.every((t,j)=>!has(J,j)||has(t,x)));
  ck(sub(ext,B)===hit,"sufficiency");
  ck((sub(ext,B)&&ext!==0)===(hit&&witness),"nonvacuity guard");
 }
 // Predicting an outcome is not affirming its antecedent.
 for(let B=1;B<16;B++)for(let H of masks(4))for(let Q of masks(4)){
  if(!(B&H)||!(B&~H)||!sub(B&H,Q))continue;g.cases++;
  ck((B&Q&H)!==0,"positive prediction compatible");
  if(B&~Q)ck(!(B&~Q&H),"negative outcome refutes scoped hypothesis");
  ck(sub(B&Q,H)===D(4).filter(x=>has(B&Q,x)).every(x=>has(H,x)),"reverse implication");
 }
 group("Fiber-saturated inductive closure versus brute force");
 for(let e of masks(9))for(let obs of masks(3))for(let init of masks(3)){
  g.cases++;let next=(a,b)=>has(e,a*3+b),same=(a,b)=>has(obs,a)===has(obs,b),S=init;
  for(;;){let T=S;for(let a of D(3))if(has(S,a))for(let b of D(3))if(next(a,b)||same(a,b))T|=1<<b;if(T===S)break;S=T;}
  let admissible=masks(3).filter(T=>sub(init,T)&&D(3).every(a=>!has(T,a)||D(3).every(b=>!(next(a,b)||same(a,b))||has(T,b))));
  ck(admissible.includes(S)&&admissible.every(T=>sub(S,T)),"least saturated closed set");
  for(let neg of masks(3))ck(!(S&neg)===admissible.some(T=>!(T&neg)),"feasible negative guard");
 }
 group("Discovery coverage, distinct head denominator and independent evaluation");
 // Distinct heads across 4 groundings with 3 possible heads, arbitrary true and known labels.
 for(let heads of products(D(3),4))for(let truth of masks(3))for(let known of masks(3))if(sub(known,truth)){
  g.cases++;let unique=[...new Set(heads)],obs=unique.filter(h=>has(known,h)).length,actual=unique.filter(h=>has(truth,h)).length;
  ck(obs<=actual&&actual<=unique.length,"known fraction lower bound");
  ck(unique.length===pc(heads.reduce((m,h)=>m|1<<h,0)),"distinct denominator");
 }
 for(let p of products([false,true],4))for(let labels of products([false,true],4)){
  g.cases++;let checked=p.map((_,i)=>i).filter(i=>p[i]===labels[i]), reverse=p.map((_,i)=>i).reverse().filter(i=>p[i]===labels[i]);
  ck(checked.join(",")===reverse.sort((a,b)=>a-b).join(","),"complete fixed checker order invariance");
 }
 const rank=(order,positives)=>positives.reduce((s,x)=>s+1/(order.filter(t=>t===x||!positives.includes(t)).indexOf(x)+1),0)/positives.length;
 ck(rank(["D","C","G"],["C"])<rank(["C","G","D"],["C"]),"sparse preference");
 ck(rank(["D","C","G"],["C","D"])>rank(["C","G","D"],["C","D"]),"complete preference reversal");
 ck([0,0,1].length!==new Set([0,0,1]).size,"grounding count differs");
 group("Adversarial semantic and evidential identification");
 const train=[[0,0],[1,1]],cross=[[0,1],[1,0]];
 ck(train.every(([t,s])=>t===s)&&cross.every(([t,s])=>t!==s),"proxy agreement not transfer");
 for(let t of [0,1]){g.cases++;let h=t;ck(h===t,"normal causal indistinguishability");h=1-t;ck(h!==t,"interventional distinction");}
 const traceA=[0,0,0],traceB=[0,1,0];ck(traceA[0]===traceB[0]&&traceA[2]===traceB[2]&&traceA[1]!==traceB[1],"boundary-only mutation");
 ck((3/(3+2))!==7/10&&7/10!==7/9,"token event conditioning");
 // Verified source references and path membership cannot establish unrelated calls predicate.
 const model={importAB:true,importBC:true,depAC:true,callAC:false};
 ck(model.importAB&&model.importBC&&model.depAC&&!model.callAC,"typed path countermodel");
 // Constant successor: base and each step true, universal false.
 const P=x=>x===0||[0,1].some(y=>0===x);
 ck(P(0)&&[0,1].every(x=>!P(x)||P(0))&&![0,1].every(P),"noninductive model");
 return {groups,total_cases:groups.reduce((a,b)=>a+b.cases,0),total_assertions:groups.reduce((a,b)=>a+b.assertions,0)};
}
if(typeof module!=="undefined"&&require.main===module)console.log(JSON.stringify(run(),null,2));
