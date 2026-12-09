# S05-LR1 — Structural, operational and denotational correspondence

**Date:** 2026-12-09. **Disposition:** ACCEPTED_WITHIN_SCOPE — targeted research and finite model only. Baseline main 153ac692708cf684775ebcd24caad495b52f7884; B3 accepted, SKG16 supplemental reconciliation and complete original archive already committed. Owner authorized resumption of unfinished work; S05 precedes S06 in R5. No S00, production, actual-repository equivalence, workflow, official OI disposition or independent mathematical qualification.

## 1. Selected source and evidence manifest

Exactly the two R5 core publications, no corpus expansion. ScholarGPT exact DOI lookups confirmed Plotkin W2007809070 and Cousot/Cousot W2043100293 on 2026-12-09. Metadata is not full reading.
- S05-R01: Gordon D. Plotkin, *The origins of structural operational semantics*, JLAP 60–61 (2004), 3–15, [DOI](https://doi.org/10.1016/j.jlap.2004.03.009), [author version](https://homepages.inf.ed.ac.uk/gdp/publications/Origins_SOS.pdf). Targeted text PDF pp.1,5–7 (local PDF numbering), especially historical opening, small state versus grand state, syntax-directed rules and the distinction between structural recursion and denotational compositionality. Screenshot access failed. Historical account is retrospective, not the original 1981 notes or proof of a universal equivalence theorem.
- S05-R02: Patrick Cousot and Radhia Cousot, *Abstract interpretation: a unified lattice model for static analysis of programs by construction or approximation of fixpoints*, POPL (1977), 238–252, [DOI](https://doi.org/10.1145/512950.512973), [authors' summary](https://cs.nyu.edu/~pcousot/COUSOTpapers/POPL77.shtml), author scan linked there. Author summary (§§3–9 descriptions) and indexed §1 text inspected; full scan text unavailable and screenshots failed. Evidence for the general framework, not independent checking of the original lattice theorems. All mathematical formulas below are explicitly our finite reconstruction.
- Reuse R5 synthesis CS-03/04/08/12, CQ-03/04/10, PE-12/15/17/19/32 anchors as mapped in prior synthesis, especially MF-12-16, MF-15-05/07, MF-19-07/08, MF-32-06/15. Reopened these grouped records; no fresh full PE reading or claim of independent proof. SKG16 reconciliation §3 alias/sign/higher-order witnesses reused as correspondence cautions, not counted as S05 fixtures.

## 2. Critical reading (LS2/4/5/8/9)

| Mode | Plotkin | Cousot/Cousot | Scoped consequence |
|---|---|---|---|
| LS2 | Does a compact configuration retain everything that affects the next event? Does structural specification imply compositional denotation? | Does the approximation retain the queried property? What establishes soundness of transfer and convergence? | Test state projection, trace and endpoint independently; do not identify structural graph with behavior. |
| LS4 | Syntax-directed transition judgment; configuration and state, labelled event, final result; distinguish description and execution. | Concrete and abstract semantic universes, ordered properties, fixed points and approximations. | Explicit interpreter profile, trace, denotation, overapproximation, quantified may/must. |
| LS5 | Syntax + state + environment → licensed step → trace → outcome. | Concrete semantics → abstract property/transfer → sound fixed-point approximation. | Keep structure, transition, observation, denotation and abstraction distinct typed records. |
| LS8 | Structural recursion in syntax is not the same as the specific compositional behavior notion discussed in author p.5. | Abstraction may be sound but imprecise. The source does not establish that arbitrary graph summaries are sound. | PC-only quotient failure; changed version; overapproximate interval may contain impossible values. |
| LS9 | Fixed syntax, environment/rules, labelled semantics, terminal convention; no arbitrary code or concurrency admitted. | Ordered domain, sound transfer, explicit concretization, initial set and resource/coverage status. | Prove local scope and currentness; budget stop does not prove convergence or nonexistence. |

## 3. Finite profile and correspondence obligations

Exactly two fixed first-order arithmetic programs over integers x in D={-2,-1,0,1,2}; no overflow, exceptions, concurrency, mutation outside declared state or real Python execution. Synthetic module inventory driver imports arith; arith exports square, negate, inc. A: t=square(x); return inc(t). B: if x<0 return negate(x), else return inc(x). Static call sites A={square,inc}, B={negate,inc}; module import edge driver→arith is a DAG. This is a declared structural manifest, not parsed production code.

Configuration (program,pc,x,t,out,version). Fixed v1 operations square(x)=x², negate(x)=−x, inc(t)=t+1. Transition relation as replay below; guard and calls are distinct labels, RETURN creates terminal output. Under v1 A and B have exactly three transitions. Independent oracle uses closed forms A(x)=x²+1, B(x)=−x for x<0 and x+1 otherwise, and explicitly predicted intermediate configurations and trace labels. By the three rule cases, the step result has that form for all D; actual oracle replay checks every member, not only end outputs. Trace agreement in this fixture is not a proof of arbitrary program equivalence or actual behavior in Python/another environment.

For a nonempty complete family T of terminating traces in declared D/profile, E(t)=call labels in trace t; May(T)=union E(t), Must(T)=intersection E(t). If T⊆U and T is nonempty, May(T)⊆May(U), Must(U)⊆Must(T). Union and intersection definitions prove the directions. A single observed event is a witness for existential occurrence only if the observation is eligible; absence in a partial family does not give a universal negative. Empty or incomplete family receives HOLD in the fixture summarizer (a conservative policy, not a denial that a checked existential witness can survive incomplete coverage). Must claims require complete declared coverage or sound universal proof. A sound overapproximation A of reachable concrete states can be justified by Init⊆A and post(A)⊆A, inductively along finite traces; an abstract implementation also requires a proved concretization/transfer correspondence, not merely a graph labelled abstract.

State reduction: PC alone identifies B initial states for x=-1 and x=1; their next labels and target PCs differ. Reuse MF-A-0004/0009/0055/0057/0060: exact deterministic macrostate operations require saturated definedness and same output label plus successor equivalence within each fiber, and version/environment binding. An existential quotient can allow nonliftable mixed transitions. No claim that all abstract state spaces must preserve every trace; declare exact versus may abstraction.

Interval comparison: multiplication of independent operands in [-2,2] gives [-4,4], increment yields [-3,5], sound enclosure of A's actual {1,2,5} but includes impossible negatives; loss of same-variable correlation. Branch-insensitive B enclosure [-2,3] versus guard-refined inputs negative [-2,-1] and nonnegative [0,2], producing [1,2] and [1,3]; union enclosure [1,3]. Correct refined result [1,3]; all arithmetic exact. No general interval analyzer adopted.

## 4. Executed finite reference

10/10 positive trace comparisons for A/B × five D inputs, all three steps, all configurations and event labels matched the direct oracle. Exactly ten named adverse controls under same two programs: declared import/call graph; infeasible branch; local unobserved vs family may; cutoff; retry profile capped at 12 (self-loop in specified model; not a claim about actual system liveness); changed inc version; PC collision; tampered trace refusal; may/must and empty/incomplete handling; imprecise interval. v2 and retry are environment perturbations of A, not extra programs. Repeated helper evaluations are checks of same fixtures, not extra positive trace counts. No external runtime, actual repository execution, static parser or original research software. Independent oracle is independently formulated, not independent external reviewer.

```json
{
  "positive": [
    {
      "program": "A",
      "x": -2,
      "output": 5,
      "events": [
        "CALL:square",
        "CALL:inc",
        "RETURN"
      ],
      "steps": 3
    },
    {
      "program": "A",
      "x": -1,
      "output": 2,
      "events": [
        "CALL:square",
        "CALL:inc",
        "RETURN"
      ],
      "steps": 3
    },
    {
      "program": "A",
      "x": 0,
      "output": 1,
      "events": [
        "CALL:square",
        "CALL:inc",
        "RETURN"
      ],
      "steps": 3
    },
    {
      "program": "A",
      "x": 1,
      "output": 2,
      "events": [
        "CALL:square",
        "CALL:inc",
        "RETURN"
      ],
      "steps": 3
    },
    {
      "program": "A",
      "x": 2,
      "output": 5,
      "events": [
        "CALL:square",
        "CALL:inc",
        "RETURN"
      ],
      "steps": 3
    },
    {
      "program": "B",
      "x": -2,
      "output": 2,
      "events": [
        "GUARD:negative",
        "CALL:negate",
        "RETURN"
      ],
      "steps": 3
    },
    {
      "program": "B",
      "x": -1,
      "output": 1,
      "events": [
        "GUARD:negative",
        "CALL:negate",
        "RETURN"
      ],
      "steps": 3
    },
    {
      "program": "B",
      "x": 0,
      "output": 1,
      "events": [
        "GUARD:nonnegative",
        "CALL:inc",
        "RETURN"
      ],
      "steps": 3
    },
    {
      "program": "B",
      "x": 1,
      "output": 2,
      "events": [
        "GUARD:nonnegative",
        "CALL:inc",
        "RETURN"
      ],
      "steps": 3
    },
    {
      "program": "B",
      "x": 2,
      "output": 3,
      "events": [
        "GUARD:nonnegative",
        "CALL:inc",
        "RETURN"
      ],
      "steps": 3
    }
  ],
  "A": {
    "status": "COMPLETE_FAMILY",
    "may": [
      "CALL:inc",
      "CALL:square"
    ],
    "must": [
      "CALL:inc",
      "CALL:square"
    ]
  },
  "B": {
    "status": "COMPLETE_FAMILY",
    "may": [
      "CALL:inc",
      "CALL:negate"
    ],
    "must": []
  },
  "roughA": [
    -3,
    5
  ],
  "roughB": [
    -2,
    3
  ],
  "refinedB": [
    1,
    3
  ],
  "controls": {
    "C01_structural_import_and_call_graph": true,
    "C02_infeasible_branch": true,
    "C03_unobserved_not_universally_absent": true,
    "C04_cutoff_not_complete": true,
    "C05_retry_cap": true,
    "C06_version_change": true,
    "C07_pc_projection_collision": true,
    "C08_invalid_trace_refusal": true,
    "C09_may_must_nonempty_complete_scope": true,
    "C10_sound_imprecise_interval": true
  },
  "cap": {
    "steps": 12,
    "status": "CUTOFF"
  }
}
```

Executable deterministic reference (Node.js compatible; no dependencies, no RNG):
```js
function replayS05(){
 const assert=(x,m)=>{if(!x)throw Error(m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),D=[-2,-1,0,1,2],profiles={v1:{offset:1,stall:false},v2:{offset:2,stall:false},retry:{offset:1,stall:true}};
 const init=(program,x,version="v1")=>({program,pc:"entry",x,t:null,out:null,version});
 function step(s){
  const e=profiles[s.version];assert(e,"profile");const next=(pc,t=s.t,out=s.out)=>({...s,pc,t,out}); 
  if(s.pc==="halt")return null;
  if(s.pc==="entry"){
   if(s.program==="A")return ["CALL:square",next("plus",s.x*s.x)];
   if(s.program==="B")return [s.x<0?"GUARD:negative":"GUARD:nonnegative",next(s.x<0?"neg":"plus",s.x)];
  }
  if(s.pc==="neg")return ["CALL:negate",next("return",-s.t)];
  if(s.pc==="plus")return e.stall?["RETRY:inc",{...s}]:["CALL:inc",next("return",s.t+e.offset)];
  if(s.pc==="return")return ["RETURN",next("halt",s.t,s.t)];
  throw Error("unknown configuration");
 }
 function run(program,x,version="v1",budget=12){
  let s=init(program,x,version);const states=[s],events=[];
  for(let i=0;i<budget&&s.pc!=="halt";i++){const [l,t]=step(s);events.push(l);states.push(t);s=t}
  return {program,x,version,states,events,status:s.pc==="halt"?"COMPLETE":"CUTOFF",output:s.out};
 }
 // Separate oracle: closed-form denotation, independently specified trace word and intermediate states.
 function oracle(p,x,version="v1"){
  const k=version==="v2"?2:1,negative=x<0,initialValue=p==="A"?x*x:x;
  const output=p==="A"?x*x+k:negative?-x:x+k;
  const middle=p==="A"?"plus":negative?"neg":"plus";
  const first=p==="A"?"CALL:square":negative?"GUARD:negative":"GUARD:nonnegative";
  const second=p==="B"&&negative?"CALL:negate":"CALL:inc";
  const state=(pc,t,out=null)=>({program:p,pc,x,t,out,version});
  return {program:p,x,version,states:[state("entry",null),state(middle,initialValue),state("return",output),state("halt",output,output)],events:[first,second,"RETURN"],status:"COMPLETE",output};
 }
 const runs=[];for(const p of ["A","B"])for(const x of D){const t=run(p,x);assert(eq(t,oracle(p,x)),"trace correspondence "+p+x);assert(t.events.length<=12,"bound");runs.push(t)}
 const select=(p)=>runs.filter(r=>r.program===p);
 const calls=r=>r.events.filter(e=>e.startsWith("CALL:")).sort();
 function summarize(rows){if(!rows.length||rows.some(r=>r.status!=="COMPLETE"))return {status:"HOLD"};const sets=rows.map(calls);return {status:"COMPLETE_FAMILY",may:[...new Set(sets.flat())].sort(),must:sets[0].filter(x=>sets.every(s=>s.includes(x))).sort()}}
 const A=summarize(select("A")),B=summarize(select("B"));
 const staticCalls={A:["CALL:inc","CALL:square"],B:["CALL:inc","CALL:negate"]};
 const modules={driver:["arith"],arith:[]};
 const dag=Object.keys(modules).every(m=>modules[m].every(n=>Object.hasOwn(modules,n)))&&eq(modules.driver,["arith"])&&modules.arith.length===0;
 const t0=run("B",0),tn=run("B",-2),cut=run("A",1,"v1",1),stall=run("A",1,"retry",12),newer=run("A",1,"v2");
 const key=t=>[t.program,t.x,t.version];const current=(t,k)=>t.status==="COMPLETE"&&eq(key(t),k);
 const tampered=JSON.parse(JSON.stringify(t0));tampered.events[1]="CALL:negate";
 const ints=[-2,2],prod=[ints[0]*ints[0],ints[0]*ints[1],ints[1]*ints[0],ints[1]*ints[1]],roughA=[Math.min(...prod)+1,Math.max(...prod)+1],roughB=[-2,3],refinedB=[1,3];
 const encloses=(interval,rows)=>rows.every(r=>interval[0]<=r.output&&r.output<=interval[1]);
 const controls={
  C01_structural_import_and_call_graph:dag&&runs.every(t=>calls(t).every(c=>staticCalls[t.program].includes(c))),
  C02_infeasible_branch:staticCalls.B.includes("CALL:negate")&&!calls(t0).includes("CALL:negate")&&t0.events[0]==="GUARD:nonnegative",
  C03_unobserved_not_universally_absent:!calls(tn).includes("CALL:inc")&&B.may.includes("CALL:inc")&&!B.must.includes("CALL:inc"),
  C04_cutoff_not_complete:cut.status==="CUTOFF"&&cut.events.length===1&&cut.output===null&&!current(cut,["A",1,"v1"]),
  C05_retry_cap:stall.status==="CUTOFF"&&stall.events.length===12&&stall.events.slice(1).every(e=>e==="RETRY:inc")&&stall.states.slice(1).every(s=>eq(s,stall.states[1])),
  C06_version_change:current(newer,["A",1,"v2"])&&eq(newer,oracle("A",1,"v2"))&&newer.output===3&&run("A",1).output===2&&!current(run("A",1),["A",1,"v2"]),
  C07_pc_projection_collision:init("B",-1).pc===init("B",1).pc&&step(init("B",-1))[0]!==step(init("B",1))[0]&&step(init("B",-1))[1].pc!==step(init("B",1))[1].pc,
  C08_invalid_trace_refusal:!eq(tampered,oracle("B",0)),
  C09_may_must_nonempty_complete_scope:eq(A.may,A.must)&&eq(B.may,["CALL:inc","CALL:negate"])&&B.must.length===0&&summarize([cut]).status==="HOLD"&&summarize([]).status==="HOLD"&&summarize([tn]).must.includes("CALL:negate"),
  C10_sound_imprecise_interval:encloses(roughA,select("A"))&&encloses(roughB,select("B"))&&encloses(refinedB,select("B"))&&roughA[0]===-3&&!select("A").some(t=>t.output===-3)&&roughB[0]<refinedB[0]
 };
 assert(Object.values(controls).every(Boolean),"control failure");return {positive:runs.map(r=>({program:r.program,x:r.x,output:r.output,events:r.events,steps:r.events.length})),A,B,roughA,roughB,refinedB,controls,cap:{steps:stall.events.length,status:stall.status}};
}
console.log(JSON.stringify(replayS05(),null,2));
```

## 5. MF and transfer

Four distinct pending atomic records MF-A-0092..0095, plus reuse MF-A-0004/0008/0009/0022/0025/0028/0038/0042/0053/0055/0057/0060/0062/0069. Existing 91 candidates and 452 historical groups unchanged. Exact endpoint/trace correspondence, quantified may/must, invariant overapproximation and correlation loss are separate obligations; not a claim of novel mathematics. SKG16-MF18/19 refine MF-A-0009/0014, not new IDs here. Keep code occurrence identity, source/version, trace event, model/assumption and authority separate; actual import/occurrence and code-to-model correspondence remain required. S05 references OI-05/07/14, OI-15 Review VI/C6 and F2k; these are documented reuse obligations, not refreshed actual consumer evidence. CRB-004 general program equivalence and broader scientific interpretation deferred; MRB-010 real source correspondence and broader abstraction proof, MRB-005 infinitary/coverage and MRB-008 broader dynamics deferred, required selected obligations not waived. No new OI, backend, architecture or production changes.

**ACCEPTED_WITHIN_SCOPE:** targeted review of exactly two approved sources at documented access levels; two bounded programs, ten positive traces plus ten controls; four pending MF candidates. The original source scan theorem qualification, actual repo correspondence and independent review remain open; no engineering admission. S06 next within owner-authorized unfinished-work resumption; S11 awaits its own scope. Stop this S05 unit.
