'use strict';
// G04.2: finite reference-relation checks only.
const pins={
  "g041-research-inventory-receipt.json": "b6f0f4d83bd32f9778bae5c2ed20f508e356066b",
  "historical-strict-dangling-reference-relation.json": "502296b81330c12f25c8f73930865018dbff3468",
  "modern-reachable-states.tsv": "f4d9b4a7326cc3d37a65a855233656d8bd11fa90",
  "modern-reachable-actions.tsv": "91f74937e9d296bde24142bdc0868f638d967ad7",
  "modern-reachable-support.tsv": "c68692a4c9edaa78fb8644dd4d9c984a67f51817",
  "modern-reachable-properties.tsv": "930ff557f5e2dbb4035be7659214ddf70f14e634",
  "modern-reachable-completion.tsv": "7d362ef862ce3152d97277021307be348a9f6919",
  "GROOVE-G02.3e-hosted-closure-result.md": "b22b79805b384444c1bb54708219c2b7a3bcc59e",
  "GROOVE-G03.3.4b-witness-semantics-and-property-quotient.md": "981a666d314fcea7c48ee14510ce0fb7a96137a0",
  "GROOVE-G03.3.5-consolidated-closure-dossier.md": "cf52e5ba128ad407fa7e1416bf9085c7baf21e7e"
};
function calculate(d){
 const need=(x,msg)=>{if(!x)throw Error(msg)},key=JSON.stringify,sorted=x=>[...x].sort(),eq=(a,b)=>key(sorted(a))===key(sorted(b)),group=(arr,k)=>{const g=new Map();for(const x of arr){const y=k(x);if(!g.has(y))g.set(y,[]);g.get(y).push(x)}return g},tally=arr=>{const h={};for(const x of arr)h[x]=(h[x]||0)+1;return h},histogram=g=>tally([...g.values()].map(v=>v.length)),uniq=(arr,msg)=>{const s=new Set(arr);need(s.size===arr.length,msg);return s},rows=n=>d[n].trimEnd().split("\n").map(x=>x.split("\t"));
 const prior=JSON.parse(d["g041-research-inventory-receipt.json"]);need(prior.status==="PASS_SCOPED_RESEARCH_INVENTORY_CONTRACT"&&prior.authorizes_new_execution===false&&prior.production===false&&prior.mdp_hold==="UNCHANGED","authority boundary");
 const h=JSON.parse(d["historical-strict-dangling-reference-relation.json"]),s=rows("modern-reachable-states.tsv"),a=rows("modern-reachable-actions.tsv"),u=rows("modern-reachable-support.tsv"),p=rows("modern-reachable-properties.tsv"),c=rows("modern-reachable-completion.tsv");
 const proj=x=>x.split("|").slice(1).join("|"),hp=x=>x.split(",")[0]+"|"+x.split(",").slice(1).join(""),embed=x=>"1234|"+hp(x);
 need(s.length===1081&&h.states.length===240&&h.arcs.length===806&&a.length===3816&&u.length===3804&&p.length===1590&&c.length===33,"frozen census");
 const states=uniq(s.map(x=>x[0]),"state identity"),hs=uniq(h.states.map(x=>x.key),"historical identity");
 need(s.every(x=>/^(?:-|1?2?3?4?)\|[01]\|[0-4]{4}$/.test(x[0])&&x[0].split("|")[0]!==""&&x.length>=6&&[x[1],x[2],x[3]].every(v=>/^[0-4]$/.test(v))),"state shape");
 need(a.every(x=>x.length===4&&states.has(x[0])&&states.has(x[3])&&["create-msg","forward","discard","leader","del-proc"].includes(x[1])&&/^[1-4](,[1-4]){0,2}$/.test(x[2])),"action endpoint or binding");
 uniq(a.map(key),"duplicate occurrence tuple");
 const support=group(a,x=>key([x[0],x[1],x[3]])),endpoint=group(a,x=>key([x[0],x[3]])),out=group(a,x=>x[0]);
 need(u.every(x=>x.length===3)&&eq(support.keys(),u.map(key)),"support correspondence");
 const props=["hasLeader","hasMsg","twoLeaders"],truth=x=>x.slice(1,4).map(v=>Number(v)>0),expectedP=s.flatMap(x=>props.flatMap((p,i)=>truth(x)[i]? [key([x[0],p,x[0]])]:[]));
 need(eq(expectedP,p.map(key)),"property truth correspondence");
 const dead=s.filter(x=>!out.has(x[0])).map(x=>x[0]);need(eq(dead.map(x=>key([x,"deadlock-completion",x])),c.map(key)),"completion correspondence");
 const full=new Set(s.filter(x=>x[0].startsWith("1234|")).map(x=>x[0]));need(eq(full,h.states.map(x=>embed(x.key))),"historical embedding");
 need(h.states.every(x=>x.key===[x.phase,...x.owners].join(",")&&props.every(z=>typeof x.properties[z]==="boolean"))&&h.arcs.every(x=>hs.has(x.source)&&hs.has(x.target)),"historical shape");
 const internal=a.filter(x=>full.has(x[0])&&full.has(x[3]));need(eq(internal.map(x=>key([x[0],x[1],Number(x[2].split(",")[x[1]==="create-msg"?0:1]),x[3]])),h.arcs.map(x=>key([embed(x.source),x.rule,x.message,embed(x.target)]))),"internal occurrence correspondence");
 const sm=new Map(s.map(x=>[x[0],x]));need(h.states.every(x=>key(truth(sm.get(embed(x.key))))===key(props.map(p=>x.properties[p]))),"embedded valuation");
 const sg=group(s,x=>proj(x[0]));need(eq(sg.keys(),h.states.map(x=>hp(x.key))),"projected carrier");
 const comp=new Set(dead),sig=(x,labelled,total)=>{let ar=(out.get(x[0])||[]).map(e=>labelled?[e[1],proj(e[3])]:[proj(e[3])]);if(total&&comp.has(x[0]))ar.push(labelled?["deadlock-completion",proj(x[0])]:[proj(x[0])]);return sorted(new Set(ar.map(key)))};
 const unstable={};for(const l of [true,false])for(const t of [false,true])unstable[(l?"labelled":"unlabelled")+"_"+(t?"total":"raw")]=[...sg].filter(([_,g])=>new Set(g.map(x=>key(sig(x,l,t)))).size>1).map(([k])=>k).sort();
 const valuationConflicts=[...sg].filter(([_,g])=>new Set(g.map(x=>key(truth(x)))).size>1).map(([k])=>k);
 const histSupport=new Set(h.arcs.map(x=>key([hp(x.source),x.rule,hp(x.target)]))),qSupport=new Set(a.map(x=>key([proj(x[0]),x[1],proj(x[3])]))),extra=sorted([...qSupport].filter(x=>!histSupport.has(x))).map(JSON.parse),missing=sorted([...histSupport].filter(x=>!qSupport.has(x))).map(JSON.parse);
 const roleGroups=group([...a.map(x=>[x[0],x[3],"action"]),...p.map(x=>[x[0],x[2],"property"]),...c.map(x=>[x[0],x[2],"completion"])],x=>key(x.slice(0,2)));
 const roleCounts=tally([...roleGroups.values()].map(v=>sorted(new Set(v.map(x=>x[2]))).join("+")));
 const collisions=[...support].filter(([_,v])=>v.length>1).map(([k,v])=>({support:JSON.parse(k),bindings:v.map(x=>x[2])}));
 const witness=["1234|1|4444","4|1|4444"].map(k=>({state:k,projection:proj(k),valuation:truth(sm.get(k)),raw_successors:out.get(k)||[],labelled_raw_signature:sig(sm.get(k),true,false).map(JSON.parse)}));
 const ug=sg.get(unstable.unlabelled_total[0]);const up=ug.flatMap(x=>ug.map(y=>[x,y])).find(([x,y])=>key(sig(x,false,true))!==key(sig(y,false,true)));
 const totalWitness=up.map(x=>({state:x[0],projected_successors:sig(x,false,true).map(JSON.parse)}));
 return {carrier:{historical:h.states.length,modern:s.length,projection_classes:sg.size,fibers:histogram(sg),valuation_conflicts:valuationConflicts,unstable_classes:unstable,raw_witness:witness,total_unlabelled_witness:totalWitness},support:{occurrences:a.length,labelled:support.size,unlabelled:endpoint.size,labelled_fibers:histogram(support),unlabelled_fibers:histogram(endpoint),collisions,transformer_self_occurrences:a.filter(x=>x[0]===x[3]).length,transformer_self_support:[...support.values()].filter(v=>v[0][0]===v[0][3]).length,role_endpoint_counts:roleCounts},quotient:{historical_support:histSupport.size,projected_modern_support:qSupport.size,extra,missing,extra_by_rule:tally(extra.map(x=>x[1])),deletion_projection_self_occurrences:a.filter(x=>x[1]==="del-proc"&&proj(x[0])===proj(x[3])).length,internal_occurrences:internal.length},authority:{production:false,authorizes_new_execution:false,mdp_hold:"UNCHANGED"}};
}
function verifyExpected(r){
 const need=(x,m)=>{if(!x)throw Error(m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),n=r.carrier,s=r.support,q=r.quotient;
 need(n.projection_classes===240&&eq(n.fibers,{1:2,2:52,4:132,8:52,15:1,16:1})&&n.valuation_conflicts.length===0,"projection census");
 const expected={labelled_raw:224,labelled_total:224,unlabelled_raw:224,unlabelled_total:223};need(Object.keys(n.unstable_classes).length===4&&Object.entries(expected).every(([k,v])=>n.unstable_classes[k].length===v),"stability census");
 need(s.labelled===3804&&s.unlabelled===3804&&eq(s.labelled_fibers,{1:3794,2:8,3:2})&&s.collisions.length===10&&s.transformer_self_occurrences===34&&s.transformer_self_support===22,"occurrence census");
 need(s.role_endpoint_counts["action+property"]===22&&s.role_endpoint_counts["completion+property"]===32,"role overlap census");
 need(q.projected_modern_support===1311&&q.historical_support===806&&q.extra.length===505&&q.missing.length===0&&q.deletion_projection_self_occurrences===850&&q.extra_by_rule["del-proc"]===215&&q.extra_by_rule.discard===23&&q.extra_by_rule.leader===71&&q.extra_by_rule.forward===196,"quotient census");
 need(r.authority.production===false&&r.authority.authorizes_new_execution===false&&r.authority.mdp_hold==="UNCHANGED","result authority");
 return true;
}
function identityFixtures(){
 const need=(x,m)=>{if(!x)throw Error(m)},id=(kind,...parts)=>JSON.stringify([kind,...parts]);
 const a=id("graph-element","run-A","graph-1","node","2"),b=id("graph-element","run-B","graph-1","node","2"),c=id("graph-element","run-A","graph-2","node","2"),e=id("graph-element","run-A","graph-1","edge","2"),r=id("rule-element","grammar","rule","node","2");
 need(new Set([a,b,c,e,r]).size===5,"typed identity separation");
 const graph={nodes:["n","m"],edges:[["e1","n","x","m"],["e2","n","x","m"]]},target={nodes:["u","v"],edges:[["f1","u","x","v"],["f2","u","x","v"]]};
 function check(nm,em){if(Object.keys(nm).length!==2||Object.keys(em).length!==2||new Set(Object.values(nm)).size!==2||new Set(Object.values(em)).size!==2||!graph.nodes.every(n=>target.nodes.includes(nm[n])))return false;return graph.edges.every(([i,s,l,t])=>target.edges.some(([j,u,k,v])=>j===em[i]&&u===nm[s]&&k===l&&v===nm[t]));}
 const nm={n:"u",m:"v"};need(check(nm,{e1:"f1",e2:"f2"})&&check(nm,{e1:"f2",e2:"f1"}),"two valid edge bijections");
 need(!check(nm,{e1:"f1",e2:"f1"})&&!check(nm,{e1:"f1"})&&!check({n:"v",m:"u"},{e1:"f1",e2:"f2"}),"invalid map rejection");
 return {typed_identity_examples:5,valid_parallel_edge_bijections:2,rejected_invalid_maps:3,scope:"synthetic two-node parallel-edge fixture, not native general morphism qualification"};
}
function exercise(d){
 const cases=[
 ["missing state","modern-reachable-states.tsv",x=>x.split("\n").slice(1).join("\n"),"frozen census"],
 ["duplicate state","modern-reachable-states.tsv",x=>{let a=x.trimEnd().split("\n");a[1]=a[0];return a.join("\n")+"\n"},"state identity"],
 ["dangling action endpoint","modern-reachable-actions.tsv",x=>x.replace("1234|0|1000","bogus"),"action endpoint or binding"],
 ["duplicate action tuple","modern-reachable-actions.tsv",x=>{let a=x.trimEnd().split("\n");a[1]=a[0];return a.join("\n")+"\n"},"duplicate occurrence tuple"],
 ["wrong internal message binding","modern-reachable-actions.tsv",x=>x.replace("create-msg\t1\t1234|0|1000","create-msg\t2\t1234|0|1000"),"internal occurrence correspondence"],
 ["support substitution","modern-reachable-support.tsv",x=>x.replace("1234|0|0004","1234|0|0000"),"support correspondence"],
 ["property role substitution","modern-reachable-properties.tsv",x=>x.replace("\thasMsg\t","\thasLeader\t"),"property truth correspondence"],
 ["completion role substitution","modern-reachable-completion.tsv",x=>x.replace("deadlock-completion","forward"),"completion correspondence"],
 ["historical message substitution","historical-strict-dangling-reference-relation.json",x=>{let y=JSON.parse(x);y.arcs[0].message=2;return JSON.stringify(y)},"internal occurrence correspondence"],
 ["authority promotion","g041-research-inventory-receipt.json",x=>{let y=JSON.parse(x);y.authorizes_new_execution=true;return JSON.stringify(y)},"authority boundary"]
 ];
 return cases.map(([name,file,mut,expected])=>{let actual="NOT_REJECTED";try{verifyExpected(calculate({...d,[file]:mut(d[file])}));}catch(e){actual=e.message;}if(actual!==expected)throw Error(name+": "+actual+" != "+expected);return{name,expected,actual,rejected:true};});
}
if(require.main===module){const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),d={};for(const [n,p] of Object.entries(pins)){const b=fs.readFileSync(path.join(__dirname,n));if(crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')!==p)throw Error('pin '+n);d[n]=b.toString('utf8');}const result=calculate(d);verifyExpected(result);console.log(JSON.stringify({result,fixtures:identityFixtures(),controls:exercise(d)},null,2));}
module.exports={calculate,verifyExpected,identityFixtures,exercise};
