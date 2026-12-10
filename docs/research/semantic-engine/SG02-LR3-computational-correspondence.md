# SG02-LR3 — Conceptual Graphs: computational correspondence and finite projection search

Date 2026-12-10. **Pass 3 COMPLETE_WITHIN_SCOPE (indexed primary-text examination and synthetic reference); SG02 conceptual/mathematical/algorithmic scope complete, engineering admission NONE.** Prior SG01 and SG02 reports recovered as indexed Markdown text; original raw-byte archive verification remains pending. Three-pass owner instruction supersedes two-round ceiling; no new named fixture families. Main baseline a7fbeff82fd56c7b6bee00e5e29b9a35abcedadf, 111 active pending MF candidates. No production code, runtime adapters, official OI, QF or S00 changes.

## 1. Primary evidence and limits

SG-R03 Chein/Mugnier, Springer ©2009 DOI 10.1007/978-1-84800-286-9, exact Library record file_000000009ddc82469398514e442def94 (427 pages). Prior recorded SHA256 498a8fa8050f5e4957d3dd406cad161b9655baefdc9da31226178dd0df3c25f4; not recomputed this session because raw materialization denied. Reopened PDF pages 143–158 = printed pp135–150, Ch6 §6.1, Defs6.1–6.6, Props6.1–6.5, Algorithms1–9, textual figure descriptions. Page 155 image retrieval failed; no claim of fresh visual collation. SG-R02 Sowa, Ch5 §5.3 printed pp223–226 = PDF252–255, actual indexed text reopened (file_000000009a7082469b6c07948f80e03e); prior SHA256 85c70ecd67109a7b6d4d33bbcad13f6b92af1c1b26d1250c648c2848d39f1fc8 not recomputed. Reopened actual SG02-LR2 full text, SG02-LR1 and SG01 reconciliation. No new literature or ScholarGPT result claimed. Ch6 algorithmic source scope only; §6.2 constraint solver taxonomy and §6.3 general order data structures, Ch7 tractable classes, general cores and complexity deferred. Source theorem/proof reconstruction distinguished from our operational contract.

## 2. LS2/LS4 — what the computation actually establishes

The book pp135–136 distinguishes full concept+relation maps, relation-only maps (isolated concepts need separate handling), and concept-only hypergraph maps. These are different operation result types, not interchangeable evidence. Source Def6.1 checks induced subgraphs whose arguments all assigned. Property6.1 limits newly completed relation checks to the rank of the last assigned argument. Algorithms1–4 distinguish first witness from all solutions. Def6.2 gives argument-position equality partition: source partition must refine target partition, so repeated query slots require identical images, whereas different query concepts may collapse. Defs6.4–6.6 and Algorithms5/6 give edge consistency. A nonempty local filter is necessary, not sufficient, for a global map (source Fig6.5). Our 3-cycle to loop-free 2-cycle discriminator is a reconstruction, not a claimed exact graphical transcription. Algorithms7–9 use forward checking and restore removed candidates on backtracking; our prototype instead copies branch-local domains and repeatedly scans constraints to fixed point. Not a verbatim implementation or complexity replication. Sowa copy/simplify equivalence, restrict/join specialization and detach/unrestrict generalization (pp224–226) depend on existential positive logical form. Joining independent witnesses strengthens a claim; projection from a more specific fact graph to a query is not arbitrary strengthening. Do not equate CGIF/Common Logic and Chein BG/SG without exact profile translation.

## 3. LS5 — formalization and algorithm

Use finite fixed vocabulary T with source lower=more-specific order, arities unary/binary in this experiment, marker set Paul/Mary/Missing, generic *. Banned conjunction {P,Q,S}. Explicit compatible partition coref; class label meet by antichain reduction and marker meet. Every relation occurrence ID and ordered argument retained. Reject unknown types/markers/relation names, duplicate IDs across sorts, missing/overlapping partition membership, incompatible class, split named marker, incorrect arity and dangling endpoint; this is typed in-memory admission, not secure raw JSON parsing or a general vocabulary validator. IDs for normalized classes are JSON arrays of sorted original IDs, avoiding delimiter collision in this selected string domain. Scope/profile fixed by invocation in research script, not immutable source snapshot receipts.

For normalized query Q and target H, D_x contains target concepts specializing x including marker condition. For relation occurrence r with ordered argument vector a, prefilter W_r by subtype, arity and partition refinement. At branch domain vector D retain S_r(D)={s in W_r: all i, s_i in D_{a_i}}. If S_r empty no solution of branch. For x in args(r), replace D_x by D_x intersect {s_i:s in S_r(D)} with i a slot of x; repeated-slot condition makes choice of i immaterial. Iterate across relations until stable or contradiction. Isolated nodes checked even when there are no relations. Source Alg5 printed pseudocode does not explicitly reject all initially empty isolated candidate sets; our explicit initial domain test is necessary for that case; no claim about authors' implementation.

Proof of safe filtering: any extension homomorphism in current domains has g(r) in S_r(D); its f(x) is therefore retained by every projection intersection. Induct over reductions and branches; a removed candidate cannot be in a solution extending that branch. Each changing pass removes at least one candidate from a finite sum of domain sizes. Thus at most sum_x |D_x| productive deletions plus a final stable pass per branch (early failure possible). Local fixed point may retain inconsistent global candidates. DFS chooses an unassigned concept with smallest remaining domain, branches over every candidate, copies domains and assigns singleton; depth ≤|C_Q|. By induction on remaining variables and safe pruning, complete DFS covers all admissible concept maps once. At complete assignment, compute exact W_r(f) and enumerate product of relation choices; full map soundness follows from every label/slot check. Empty query one empty map; empty target with nonempty query no map. The oracle independently enumerates all class assignments using an explicit upward membership table and original class partitions/relational rows, not norm/reduce/solve or subtype helper. It checks full map sets and projected sets; not independent researcher review, and shares fixed semantic vocabulary/fixture assumptions and output key comparison.

ALL enumerates occurrence maps, PROJECT distinct class assignments (not a general distinguished-variable query), ONE returns first occurrence witness and does not assert enumeration completeness. Complete no match is non-entailment only under P2 theorem assumptions, not factual falsity. Source canonical model is not implemented afresh in P3; P2 independently checked its selected cases. A positive proof of graph entailment is conditional on admitted source graph and vocabulary, not physical truth or provenance authority. For cutoffs return PARTIAL if returned witnesses exist, UNKNOWN_CUTOFF otherwise; one checked witness can settle existential match while leaving enumeration incomplete. REFUSED invalid input. No silent mode substitution.

## 4. LS8/LS9 — bounded experiment

Reused F01–F12 from LR2; fixed nine concept primitives/five relation types, graph ≤12 concept+relation vertices, query ≤6, no fresh individuals, explicit coref. F12 retained 16 edge subsets ×4 queries; two directed cycle graph as adverse perturbation within existing F12, not a new named family. No actual backend/source parser, no performance competition, no live model. Budget 4096 DFS-node/full-output events; preprocessing and individual propagation work bounded separately by input sizes and decreasing domains. This is not a wall-clock/memory budget. Deletion diagnostic capped 256; not a replay-complete proof certificate. Arbitrary JS objects/prototype fields/unknown extra fields not hardened; all fixture objects are controlled. Source/graph/profile version binding, complete independently checkable negative receipt, immutable source evidence and generic input schema still engineering obligations. PROJECT does not emit full per-answer witnesses; oracle verifies entire set in this controlled experiment, a consumer requiring receipt must request/transport witnesses. ONE reports enumeration incomplete even if exactly one exists. No inference of actual model nonexistence from named marker absence or syntax ban. F09 retains P2's distinct syntax/model distinction; P3 tests refusal not model co-denotation again.

Executed deterministic JS twice in original experiment and twice in archival replay below; 345/345 assertions each, 82 legal graph/query comparisons (ALL/PROJECT/ONE), 64 F12 grid pairs, 12/12 named families. For grid pairs, expected cardinality obtained from independent oracle rather than external manual table; do not count as separate proof. Eight explicit malformed controls (F03 one, F06 seven), plus F07 split named class and F09 incompatible marker class. F10 four full mappings, one projected class assignment; budget 4 returned exactly one full mapping, PARTIAL, complete false; budget 0 UNKNOWN_CUTOFF; odd cycle local filters nonempty at root but exhaustive result COMPLETE_NO_MATCH (3 DFS events); budget 1 UNKNOWN_CUTOFF. Max complete ALL events in executed legal comparisons 11; not theoretical bound or benchmark. Source §6.1 algorithms provide theoretical foundation, our proof scope is this specific variant.

| Family | Checks | Scope |
|---|---:|---|
| F01 | 8 | Subtype direction |
| F02 | 8 | Noninjective and repeated slots |
| F03 | 5 | Role reversal and arity refusal |
| F04 | 4 | Parallel occurrence |
| F05 | 8 | Common witness vs separate |
| F06 | 8 | Label/partition validation |
| F07 | 6 | Coref quotient and source occurrence |
| F08 | 12 | Empty/isolated/missing marker |
| F09 | 5 | Marker syntax vs semantics |
| F10 | 8 | Full vs projected result |
| F11 | 8 | Mutual hom vs occurrence counts |
| F12 | 265 | Finite grid, cyclic counterexample and real cutoff |
| Total | 345 | 12 families |

## 5. Portfolio, MF and backlog

Operation-dependent representations: original occurrence incidence graph for exact source and relation witnesses; compatible normalized class view for coref homomorphism; relational upward-closure rows for separate satisfaction/match oracle; concept-only ordered hypergraph result for projected matches when occurrence identity not required. A normalized match need not lift to an ordinary raw-node match; preserve class membership and relation occurrence IDs, never mutate source to normalize. Binary direct-edge view remains adequate for selected binary occurrence operations, not general grouped logic. No universal model selection.

P1-C1 witness product refines MF-A-0021; P1-C2 coref satisfaction/class-map correspondence, P1-C3 canonical-model equivalence, P2-C5 antichain/GLB, P1-C4 finite candidate filtering and search: distinguish from MF-A-0004/0008/0015/0025/0043/0055/0060/0062. P2-C6 unique core up to isomorphism conditional, not physical canonicalizer (MF-A-0111). Retain local keys in recovered reports; candidate-specific scope/assumptions/proof available there. No numerical IDs assigned in this pass; register-wide deduplication and formal candidate intake still pending, not waived. Independent qualification and selected actual codec/operation/receipt correspondence mandatory before engineering. MRB-010 selected scope proof and actual correspondence, general core/advanced constraint optimization deferred. MRB-001 unrestricted logical calculus, MRB-005 fresh witnesses, CRB-002 alignment/identity, CRB-004 source-world science/software meaning, CRB-007 migration deferred. No new backlog packages. SG03 Alpha is next only on explicit authorization; source diagram and raw archive verification residual not a claim of full source collation. No automatic fourth pass unless a material selected obligation demands it.

## 6. Executable reference (standalone JavaScript; research only)

The following replay re-executes the original experiment logic and fixture sequence; commentary-only differences. No production file or external dependency.

```javascript
function experiment(){
const T=['Top','Person','Child','Boy','Object','Car','P','Q','S'], parents={Boy:['Child'],Child:['Person'],Car:['Object'],Person:['Top'],Object:['Top'],P:['Top'],Q:['Top'],S:['Top'],Top:[]}, ar={relates:2,owns:2,knows:2,r:1,s:1},markers=['Paul','Mary','Missing'];
function below(a,b){return a===b||(parents[a]||[]).some(x=>below(x,b))}
const le=(a,b)=>b.every(y=>a.some(x=>below(x,y))), minimal=a=>[...new Set(a)].filter(x=>!a.some(y=>y!==x&&below(y,x))).sort(), acceptable=a=>!le(a,['P','Q','S']), rel=(a,b)=>a===b||a==='owns'&&b==='relates';
const node=(id,t='Person',m='*')=>({id,t:t.split(' '),m}), edge=(id,p,...a)=>({id,p,a}), graph=(c=[],r=[],k=c.map(x=>[x.id]))=>({c,r,k});
const fail=m=>{throw Error(m)};
function norm(g,cap){
 if(!g||!Array.isArray(g.c)||!Array.isArray(g.r)||!Array.isArray(g.k))fail('shape');
 if(g.c.length+g.r.length>cap)fail('size');
 const ids=new Set(),C=new Map(),q=new Map(),classes=new Map();
 for(const x of g.c){if(typeof x.id!=='string'||!x.id||ids.has(x.id)||!Array.isArray(x.t)||!x.t.length||x.t.some(t=>!T.includes(t))||minimal(x.t).length!==x.t.length||!acceptable(x.t)||!['*',...markers].includes(x.m))fail('concept');ids.add(x.id);C.set(x.id,x)}
 for(const x of g.r){if(typeof x.id!=='string'||!x.id||ids.has(x.id)||!Object.hasOwn(ar,x.p)||!Array.isArray(x.a)||x.a.length!==ar[x.p]||x.a.some(c=>!C.has(c)))fail('relation');ids.add(x.id)}
 const named=new Map(),nc=[];
 for(const raw of g.k){if(!Array.isArray(raw)||!raw.length||raw.some(x=>!C.has(x)))fail('partition');const k=[...raw].sort(),id=JSON.stringify(k);for(const x of k){if(q.has(x))fail('partition overlap');q.set(x,id)}const t=minimal(k.flatMap(x=>C.get(x).t)),ms=[...new Set(k.map(x=>C.get(x).m).filter(x=>x!=='*'))];if(!acceptable(t)||ms.length>1)fail('class compatibility');const m=ms[0]||'*';if(m!=='*'&&named.has(m))fail('split named class');named.set(m,id);nc.push({id,t,m});classes.set(id,k)}
 if(q.size!==C.size)fail('partition coverage');
 return {c:nc.sort((a,b)=>a.id.localeCompare(b.id)),r:g.r.map(x=>({...x,a:x.a.map(c=>q.get(c))})),q,classes};
}
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b), key=f=>JSON.stringify(Object.entries(f).sort()), wkey=w=>JSON.stringify([key(w.f),key(w.g)]), sort=a=>a.sort();
function solve(rawQ,rawH,mode='ALL',budget=4096,propagate=true){
 let Q,H;try{if(!['ALL','ONE','PROJECT'].includes(mode)||!Number.isInteger(budget)||budget<0||budget>4096)fail('option');Q=norm(rawQ,6);H=norm(rawH,12)}catch(e){return {status:'REFUSED',reason:e.message,steps:0,maps:[],answers:[],complete:false}}
 let ds=new Map(Q.c.map(x=>[x.id,H.c.filter(y=>le(y.t,x.t)&&(x.m==='*'||x.m===y.m)).map(y=>y.id)]));
 const rs=new Map(Q.r.map(x=>[x.id,H.r.filter(y=>rel(y.p,x.p)&&x.a.every((a,i)=>x.a.every((b,j)=>a!==b||y.a[i]===y.a[j])))]));
 let steps=0,stopped=false,found=false,pruned=0;const maps=[],answers=[], seen=new Set(),deleted=[];
 function tick(){if(steps>=budget){stopped=true;return false}steps++;return true}
 function reduce(d){
   let changed=true;
   while(changed){changed=false;if([...d.values()].some(v=>!v.length))return false;
     for(const r of Q.r){const candidates=rs.get(r.id).filter(s=>r.a.every((a,i)=>d.get(a).includes(s.a[i])));if(!candidates.length)return false;
       if(propagate)for(const a of new Set(r.a)){const i=r.a.indexOf(a),old=d.get(a),next=old.filter(v=>candidates.some(s=>s.a[i]===v));if(next.length!==old.length){pruned+=old.length-next.length;changed=true;d.set(a,next);if(deleted.length<256)deleted.push([r.id,a,old.filter(v=>!next.includes(v))]);if(!next.length)return false}}
     }
   }return true
 }
 function dfs(f,d){
   if(stopped||mode==='ONE'&&found)return;
   if(!tick())return;
   if(!reduce(d))return;
   if(Object.keys(f).length===Q.c.length){
     const choices=Q.r.map(r=>rs.get(r.id).filter(s=>r.a.every((a,i)=>f[a]===s.a[i])));
     if(choices.some(a=>!a.length))return;
     const k=key(f);if(!seen.has(k)){answers.push({...f});seen.add(k)}
     function emit(i,g){if(stopped||mode==='ONE'&&found)return;if(i===Q.r.length){if(!tick())return;maps.push({f:{...f},g:{...g}});found=true;return}const r=Q.r[i];for(const s of choices[i]){emit(i+1,{...g,[r.id]:s.id});if(stopped||mode==='ONE'&&found)break}}
     if(mode==='PROJECT'){found=true;return}emit(0,{});return
   }
   const x=Q.c.filter(x=>!Object.hasOwn(f,x.id)).sort((a,b)=>d.get(a.id).length-d.get(b.id).length||a.id.localeCompare(b.id))[0].id;
   for(const v of d.get(x)){const dd=new Map([...d].map(([k,a])=>[k,[...a]]));dd.set(x,[v]);dfs({...f,[x]:v},dd);if(stopped||mode==='ONE'&&found)break}
 }
 dfs({},ds);
 const validAnswers=mode==='PROJECT'?answers:[...new Map(maps.map(w=>[key(w.f),w.f])).values()];
 return {status:stopped?(maps.length||validAnswers.length?'PARTIAL':'UNKNOWN_CUTOFF'):mode==='ONE'&&found?'WITNESS_FOUND':found?'COMPLETE_MATCH':'COMPLETE_NO_MATCH',complete:!stopped&&!(mode==='ONE'&&found),steps,pruned,maps,answers:validAnswers,deleted};
}
function oracle(Q,H){
 const ancestors={Top:['Top'],Person:['Person','Top'],Child:['Child','Person','Top'],Boy:['Boy','Child','Person','Top'],Object:['Object','Top'],Car:['Car','Object','Top'],P:['P','Top'],Q:['Q','Top'],S:['S','Top']};
 const groups=g=>g.k.map(a=>({id:JSON.stringify([...a].sort()),members:a.map(id=>g.c.find(x=>x.id===id))}));
 const A=groups(Q),B=groups(H),idx=(g,x)=>g.find(k=>k.members.some(m=>m.id===x)).id,rows=H.r.flatMap(r=>(r.p==='owns'?['owns','relates']:[r.p]).map(p=>({p,id:r.id,tuple:r.a.map(a=>idx(B,a))})));
 let out=[];
 function walk(i,f){if(i===A.length){let opts=Q.r.map(r=>rows.filter(s=>s.p===r.p&&eq(s.tuple,r.a.map(a=>f[idx(A,a)]))));function ext(j,g){if(j===Q.r.length){out.push({f:{...f},g:{...g}});return}for(const s of opts[j])ext(j+1,{...g,[Q.r[j].id]:s.id})}ext(0,{});return}
 const a=A[i];for(const b of B){const ty=new Set(b.members.flatMap(x=>x.t.flatMap(t=>ancestors[t]))),ms=b.members.filter(x=>x.m!=='*').map(x=>x.m);if(a.members.every(x=>x.t.every(t=>ty.has(t))&&(x.m==='*'||ms.includes(x.m))))walk(i+1,{...f,[a.id]:b.id})}}
 walk(0,{});return out;
}
const checks={},runs=[];function check(id,v){if(!v)fail('assert '+id);checks[id]=(checks[id]||0)+1}
function compare(id,q,h,expected){const a=solve(q,h),o=oracle(q,h);check(id,a.complete&&eq(sort(a.maps.map(wkey)),sort(o.map(wkey))));check(id,a.maps.length===expected);const p=solve(q,h,'PROJECT');check(id,p.complete&&eq(sort(p.answers.map(key)),sort([...new Set(o.map(w=>key(w.f)))])));const one=solve(q,h,'ONE');check(id,expected?one.status==='WITNESS_FOUND'&&o.some(w=>wkey(w)===wkey(one.maps[0])):one.status==='COMPLETE_NO_MATCH');runs.push({id,maps:a.maps.length,projected:p.answers.length,steps:a.steps,pruned:a.pruned});return a}
const Q=graph([node('x'),node('y','Object')],[edge('q','relates','x','y')]),H=graph([node('a','Child','Paul'),node('b','Car')],[edge('h','owns','a','b')]);
compare('F01',Q,H,1);compare('F01',H,Q,0);
const Q2=graph([node('x'),node('y')],[edge('q','knows','x','y')]),H2=graph([node('a')],[edge('h','knows','a','a')]);compare('F02',Q2,H2,1);compare('F02',graph([node('x')],[edge('q','knows','x','x')]),graph([node('a'),node('b')],[edge('h','knows','a','b')]),0);
const Q3=graph([node('x','Person','Paul'),node('y','Person','Mary')],[edge('q','knows','x','y')]);compare('F03',Q3,graph([node('a','Person','Paul'),node('b','Person','Mary')],[edge('h','knows','b','a')]),0);check('F03',solve(Q3,graph([node('a')],[edge('bad','knows','a')])).status==='REFUSED');
const H4=graph(H.c,[...H.r,edge('h2','owns','a','b')]);compare('F04',Q,H4,2);
const common=graph([node('x')],[edge('q1','r','x'),edge('q2','s','x')]),split=graph([node('a'),node('b')],[edge('h1','r','a'),edge('h2','s','b')]),sep=graph([node('x'),node('y')],[edge('q1','r','x'),edge('q2','s','y')]);compare('F05',common,split,0);compare('F05',sep,split,1);
check('F06',eq(minimal(['Boy','Child','Person']),['Boy']));for(const bad of [graph([node('a','P'),node('b','Q'),node('c','S')],[],[['a','b','c']]),graph([node('a','Person','Paul'),node('b','Person','Mary')],[],[['a','b']]),graph([node('a','Boy Child')]),graph([node('a','Alien')]),graph([node('a'),node('a')]),graph([node('a')],[],[['a'],['a']]),graph([node('a')],[],[])])check('F06',solve(Q,bad).status==='REFUSED');
const G7=graph([node('x','Person','Paul')],[edge('q1','r','x'),edge('q2','s','x')]),H7=graph([node('a','Person','Paul'),node('b','Person','Paul')],[edge('h1','r','a'),edge('h2','s','b')],[['a','b']]);const w7=compare('F07',G7,H7,1);check('F07',w7.maps[0].f['["x"]']==='["a","b"]');check('F07',solve(G7,graph(H7.c,H7.r)).status==='REFUSED');
const empty=graph(),iso=graph([node('x','Top')]),miss=graph([node('x','Top','Missing')]);compare('F08',iso,empty,0);compare('F08',empty,empty,1);compare('F08',miss,H,0);
const two=graph([node('a','Person','Paul'),node('b','Person','Mary')]);compare('F09',two,two,1);check('F09',solve(two,graph(two.c,[],[['a','b']])).status==='REFUSED');
const qq=graph(Q.c,[...Q.r,edge('q2','relates','x','y')]);compare('F10',qq,H4,4);compare('F10',iso,H2,1);
compare('F11',H,H4,2);compare('F11',H4,H,1);
const U=['a','b'],E=U.flatMap(a=>U.map(b=>[a,b])),qs=[graph([node('x')],[edge('q','knows','x','x')]),graph([node('x'),node('y')],[edge('q1','knows','x','y'),edge('q2','knows','y','x')]),Q3,graph([node('x','Person','Mary')],[edge('q','knows','x','x')])];let f12=0;
for(let mask=0;mask<16;mask++){const h=graph([node('a','Person','Paul'),node('b','Person','Mary')],E.filter((e,i)=>mask>>i&1).map((e,i)=>edge('h'+i,'knows',...e)));for(const q of qs){const o=oracle(q,h);compare('F12',q,h,o.length);f12++}}
const triangle=graph([node('x'),node('y'),node('z')],[edge('q1','knows','x','y'),edge('q2','knows','y','z'),edge('q3','knows','z','x')]),bip=graph([node('a'),node('b')],[edge('h1','knows','a','b'),edge('h2','knows','b','a')]);compare('F12',triangle,bip,0);check('F12',solve(triangle,bip,'ALL',1).status==='UNKNOWN_CUTOFF');check('F12',solve(qq,H4,'ALL',4).status==='PARTIAL');check('F12',solve(qq,H4,'ALL',0).status==='UNKNOWN_CUTOFF');check('F12',solve(qq,H4,'ALL',4096,false).maps.length===4);check('F12',solve(qq,H4,'ALL',4).maps.every(w=>oracle(qq,H4).some(o=>wkey(o)===wkey(w))));
return {checks,total:Object.values(checks).reduce((a,b)=>a+b,0),comparisons:runs.length,f12,triangle:solve(triangle,bip),partial:solve(qq,H4,'ALL',4),maxSteps:Math.max(...runs.map(r=>r.steps)),example:runs.filter(r=>r.id!=='F12')};
}
const a=experiment(), b=experiment();
if(JSON.stringify(a)!==JSON.stringify(b)) throw Error("nonreproducible");
console.log(JSON.stringify(a,null,2));
```

Actual archival replay output:

```json
{
  "checks": {
    "F01": 8,
    "F02": 8,
    "F03": 5,
    "F04": 4,
    "F05": 8,
    "F06": 8,
    "F07": 6,
    "F08": 12,
    "F09": 5,
    "F10": 8,
    "F11": 8,
    "F12": 265
  },
  "total": 345,
  "comparisons": 82,
  "f12": 64,
  "triangle": {
    "status": "COMPLETE_NO_MATCH",
    "complete": true,
    "steps": 3,
    "pruned": 4,
    "maps": [],
    "answers": [],
    "deleted": [
      [
        "q1",
        "[\"y\"]",
        [
          "[\"a\"]"
        ]
      ],
      [
        "q2",
        "[\"z\"]",
        [
          "[\"b\"]"
        ]
      ],
      [
        "q1",
        "[\"y\"]",
        [
          "[\"b\"]"
        ]
      ],
      [
        "q2",
        "[\"z\"]",
        [
          "[\"a\"]"
        ]
      ]
    ]
  },
  "partial": {
    "status": "PARTIAL",
    "complete": false,
    "steps": 4,
    "pruned": 0,
    "maps": [
      {
        "f": {
          "[\"x\"]": "[\"a\"]",
          "[\"y\"]": "[\"b\"]"
        },
        "g": {
          "q": "h",
          "q2": "h"
        }
      }
    ],
    "answers": [
      {
        "[\"x\"]": "[\"a\"]",
        "[\"y\"]": "[\"b\"]"
      }
    ],
    "deleted": []
  },
  "maxSteps": 11,
  "example": [
    {
      "id": "F01",
      "maps": 1,
      "projected": 1,
      "steps": 4,
      "pruned": 0
    },
    {
      "id": "F01",
      "maps": 0,
      "projected": 0,
      "steps": 1,
      "pruned": 0
    },
    {
      "id": "F02",
      "maps": 1,
      "projected": 1,
      "steps": 4,
      "pruned": 0
    },
    {
      "id": "F02",
      "maps": 0,
      "projected": 0,
      "steps": 1,
      "pruned": 0
    },
    {
      "id": "F03",
      "maps": 0,
      "projected": 0,
      "steps": 1,
      "pruned": 0
    },
    {
      "id": "F04",
      "maps": 2,
      "projected": 1,
      "steps": 5,
      "pruned": 0
    },
    {
      "id": "F05",
      "maps": 0,
      "projected": 0,
      "steps": 1,
      "pruned": 1
    },
    {
      "id": "F05",
      "maps": 1,
      "projected": 1,
      "steps": 4,
      "pruned": 2
    },
    {
      "id": "F07",
      "maps": 1,
      "projected": 1,
      "steps": 3,
      "pruned": 0
    },
    {
      "id": "F08",
      "maps": 0,
      "projected": 0,
      "steps": 1,
      "pruned": 0
    },
    {
      "id": "F08",
      "maps": 1,
      "projected": 1,
      "steps": 2,
      "pruned": 0
    },
    {
      "id": "F08",
      "maps": 0,
      "projected": 0,
      "steps": 1,
      "pruned": 0
    },
    {
      "id": "F09",
      "maps": 1,
      "projected": 1,
      "steps": 4,
      "pruned": 0
    },
    {
      "id": "F10",
      "maps": 4,
      "projected": 1,
      "steps": 7,
      "pruned": 0
    },
    {
      "id": "F10",
      "maps": 1,
      "projected": 1,
      "steps": 3,
      "pruned": 0
    },
    {
      "id": "F11",
      "maps": 2,
      "projected": 1,
      "steps": 5,
      "pruned": 0
    },
    {
      "id": "F11",
      "maps": 1,
      "projected": 1,
      "steps": 4,
      "pruned": 0
    }
  ]
}
```
