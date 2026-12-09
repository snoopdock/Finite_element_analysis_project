# S06-LR1 — Information recovery, abduction and bounded emergent discovery

**Date:** 2026-12-09. **Disposition:** ACCEPTED_WITHIN_SCOPE — targeted literature and synthetic bounded reference only. Main baseline 9faad0f7b0bc40a9daab378773782eb61776b942. Owner authorized resumption of unfinished work; S05 verified in commit 0214dd566017ca1010cf4e0d8af3f2346f96138e. The [SKG16 reconciliation](S06-S11-SKG16-supplement-reconciliation.md) is supplemental, not a fourth core source or extra S06 fixture. No implementation, S00, official OI disposition, production backend choice, actual consumer validation or independent mathematical qualification.

## 1. Selected source and evidence manifest

Exactly three approved R5 core publications, no expanded core corpus.
- S06-R01 / U11: John Corcoran, *Information Recovery Problems*, Theoria 10(24), 1995, 55–78. Exact uploaded CORIRP.1.pdf, SHA-256 prefix c52a70d965dc. Reopened PDF text §§1–2 and visually inspected local PDF pp.1,4, including unrestricted/independent recovery terminology; reused [PE-20](primary-examination/PE-20-U11-information-recovery-problems.md) and its MF-20-01/07 grouped statements for the restricted-expressivity direction. The finite Boolean proof below is our reconstruction. No full requalification of the number-theoretic examples or published algorithms.
- S06-R02: Christian Meilicke, Melisachew Wudage Chekol, Patrick Betz, Manuel Fink and Heiner Stuckenschmidt, *Anytime bottom-up rule learning for large-scale knowledge graph completion*, The VLDB Journal 33, 131–161 (2024; published online 16 June 2023), [DOI and corrected publisher text](https://doi.org/10.1007/s00778-023-00800-5). ScholarGPT/OpenAlex W4380986083 confirmed. Targeted publisher-text examination: introduction, §§3.1, 3.3, 3.4 and 6.3, including language bias, object-identity restrictions, projected-head confidence, and sampling limitations. [Publisher correction](https://doi.org/10.1007/s00778-025-00918-8), published 29 May 2025, corrects the spelling of Stuckenschmidt's name; not a methodological correction. The 2019 IJCAI predecessor is historical lineage, not an additional core source or newly completed source reading. No original implementation execution or benchmark replication.
- S06-R03: Haotong Yang, Zhouchen Lin, Muhan Zhang, *Rethinking Knowledge Graph Evaluation Under the Open-World Assumption*, NeurIPS 2022, [proceedings PDF](https://proceedings.neurips.cc/paper_files/paper/2022/file/378226e5df7eded3e401de5c9493143c-Paper-Conference.pdf). Targeted extracted text pp.1–4, especially Table 1, §§2–4 and the missing-fact/prediction model. Screenshot attempts failed; no independent check of the full appendix proof or empirical replication. Our fixed finite ranking reversal is an independent counterexample in the same problem class, not a reproduction of their data or stochastic theorem.

ScholarGPT retrieval recovered the AnyBURL DOI record (W4380986083) and native arXiv record 2209.08858v1 for Yang et al. in this session; U11 is the supplied primary source. Metadata is not proof or full-text qualification. R5 synthesis CS-02/06, CQ-06; relevant PE-01/06/16/18/19/20/21/22 anchors reused through synthesis and grouped MF-20-01/07 and MF-21-07/08/09. No fresh full PE review. B1–B3 epistemic and authority boundaries remain intact.

## 2. Critical reading (LS2/4/5/8/9)

| Mode | Corcoran | AnyBURL | Yang et al. |
|---|---|---|---|
| LS2 | Does an admissible supplement recover exactly the lost information? Does it identify the original source or only an equivalent proposition? | Does the learned grammar exclude shortcuts, repeated bindings and unsupported rule heads? What does a confidence denominator count? | Is a metric measuring relation discovery or agreement with an incomplete test set? |
| LS4 | P entails C; recover S with P entailing S and C∧S entailing P. Independent recovery adds logical incomparability with C. | Path-derived candidate rules, grounded body witnesses, head projection, support/confidence, constrained language bias. | Full versus sparse test facts, filtered ranks, MRR and missing-label assumptions. |
| LS5 | Known premise → weakened conclusion + supplement → equivalent recovered proposition. | Graph facts → bounded pattern groundings → proposed head → scoring/verification. | Fixed query universe → missing labels → observed ranks → possible distortion of model comparisons. |
| LS8 | Trivial P and standard conditional are solutions in unrestricted Boolean scope; not evidence of uniquely recoverable source provenance. | Repeated body groundings may share a projected head. Observed support is not logical validity, and a sampled estimator is not an exhaustive relation checker. | Their theoretical results depend on the stated stochastic model. Our reversal is deterministic and smaller; no general claim all ranking evaluations fail. |
| LS9 | Common language and model universe, P⊨C, expressivity and independence restrictions. | Fixed entity universe and typed relations, declared binding restrictions, complete body coverage only within cap, independent evidence. | Known labels sound in chosen scope, exact candidate universe and filter policy; missing positives are not explicit negatives. |

## 3. Mathematical distinctions and reconstruction

### 3.1 Recovery is not abduction or source reconstruction

Let Ω be a finite Boolean model universe and use the same symbols P,C,S for truth sets. Assume P⊆C. The three recovery conditions are P⊆C, P⊆S, C∩S⊆P, so exact recovery is C∩S=P. Equivalently P⊆S⊆P∪(Ω∖C): the forward implication follows by excluding C∖P from S; the reverse by intersecting the bounds with C. The strongest solution P is trivial; the weakest standard conditional C→P is (Ω∖C)∪P. With unrestricted Boolean expressivity, every subset of Ω∖C may be added to P, giving 2^|Ω∖C| distinct truth sets. This does not recover the identity, history or wording of a source; it assumes P already known and fixes the model universe. Logical independence means neither C⊆S nor S⊆C, not statistical independence. A restricted grammar can omit all solutions despite unrestricted existence. If P=C, every solution must contain C and independent recovery is impossible.

In the one fixed four-valuation example, P=p∧q, C=p. P, q and C→P solve; q and C→P are independent of C; C and true fail. All 16 truth sets are checked by direct intersection versus interval; four unrestricted solution extents. Restricting grammar to C and true leaves none. The truth-set calculation is a bounded proof discriminator, not an additional domain graph or candidate application.

### 3.2 Missing-result abduction

Declared toy background: a = import-resolution failure, b = stale artifact, observation O=a∨b. These are stipulated alternatives under a synthetic model, not claims about a repository incident. Both hypotheses a and b are consistent and imply O under the model, yet O entails neither. Both may be present simultaneously; no exclusivity assumption. Check a to discriminate or refute a particular alternative, but a=true alone does not settle b. Joint observation of (a,b) discriminates the three compatible worlds. An inconsistent explanation is not admissible merely because it entails O; allow only the two predeclared candidate hypotheses. Preserve competing contexts, do not assert root cause, and attach observation requests and their scope. No proof of causal mechanism or remediation authorization from a logical sufficient condition.

### 3.3 Bounded graph discovery versus verified evidence

A finite positive rule body yields a set of full grounded substitutions; project to distinct signed heads for the proposed relation. Multiple body witnesses for a head remain separate origins. If D_r is the exact distinct head set for a rule and T the sound observed training positives of the same sign, |D_r∩T|/|D_r| is an observed hit fraction (undefined for empty D_r). If T⊆V, where V is the true signed extension in the same scope, then the observed fraction is at most |D_r∩V|/|D_r|. This is an elementary finite-set inequality, not a calibrated probability, and cannot be carried across an approximate denominator or changed snapshot. Confidence based on projected heads differs from counting all body witnesses. Rule-head proposals, reviewed support, refutation, unlabeled unknown, conflict, authority and coverage are independent. No negative conclusion from omitted edges, cutoff, missing labels or a zero training fraction. SKG's Q/F/B and scoring distinctions are relevant to retrieval; they do not supply a logical proof or rank-to-truth threshold.

## 4. Exactly two synthetic domain graphs

Software fixture: seven module entities A–G plus tag t. Direct imports A→B, B→C, A→D, D→C, E→F. The declared target dep is positive-length transitive import reachability in this closed synthetic manifest, not runtime call or causal dependency. Tag annotations A,C,G share t. Two training target positives; held-out reviewed positives A→C,D→C; explicit reviewed negatives A→G,C→A,G→A. A→D deliberately remains unlabeled in the review ledger despite the independent reference oracle finding it true.

Scientific-syntax fixture: eight quantity entities a,l,w,v,h,m,r,q plus tag t. Stipulated formulas a=l*w, v=a*h, m=v*r; q is unrelated. Direct variable-use arcs from defined quantity to RHS variables. Target dep means transitive syntactic definition-use reachability only, not physical/causal dependence, dimensional adequacy, numerical solution or measured fact. Tags m,l,q share t. Reviewed positives and negatives are fixed, disjoint from training target labels. The verifier uses BFS on stipulated manifests, independently of the rule joins; no actual code parser or scientific solver was run. Offline truth flags demonstrate the difference between withheld labels and known negatives; they are not inputs to rule generation or authority decisions.

One shared grammar of five templates: R1 direct(x,y)→+dep(x,y); R2 direct(x,z)∧direct(z,y)→+dep(x,y); R3 tag(x,z)∧tag(y,z)→+dep(x,y); R4 same two-step body as R2 but proposes −dep(x,y), deliberately conflicting; R5 dynamicObservation(x,y)→+dep(x,y) with no such body facts. Pairwise distinct variable assignments stipulated for this profile, with typed endpoint checks. No fresh entities. No learned rule is admitted as a licensed Horn rule. Exact joined substitutions within preallocated cap; two rounds per graph, one complete grammar enumeration (budget 22) and one capped prefix (budget 2); both budgets sum to at most 24. A cutoff result is not declared complete even if its last processed candidate happened to be the last possible one. Budget counts successful full body grounding applications, not every internal join comparison, verifier operation or time unit. No unbounded search or performance contest.

| Fixture | Nodes incl. tag | Assertions incl. labels | Full applications | Capped applications | Total |
|---|---:|---:|---:|---:|---:|
| software | 8 | 15 | 15 | 2 | 17 |
| scientific-syntax | 9 | 18 | 20 | 2 | 22 |

### 4.1 Results

| Fixture | Training match | Reviewed supported hypothesis | Refuted | Unknown |
|---|---:|---:|---:|---:|
| software | 2 | 2 | 4 | 4 |
| scientific-syntax | 2 | 4 | 5 | 9 |
Counts are unique signed candidate heads within each full run, not grounding counts or independent observations. R2 in software has two distinct body witnesses for A→C, one head. R3 proposes reviewed negatives as well as unknowns and supported relations. R2/R4 produce opposing proposals without making both into accepted beliefs. R5 has zero applications and undefined confidence. Scientific m→l is unlabeled despite a reference path through v and a; l→q is also unlabeled but false in the stipulated reference. Both stay UNKNOWN before independent label admission. Cutoff before A→C does not establish its absence. All 12 named checks passed; no production tests or observed consumer behavior.

### 4.2 Deterministic open-world ranking discriminator

Same software fixture; restricted evaluation universe {C,D,G} for query dep(A,?), training A→B outside the scored subset. C and D are true in the stipulated manifest; G is explicit negative. Only C is known positive in the sparse label set. Ranked lists A=(D,C,G), B=(C,G,D); filtered rank ignores other known positives relative to the evaluated target. Sparse MRR: A=1/2, B=1. Full-label MRR: A=1, B=3/4. The preference reverses under complete labels. No claim these are actual model outputs, that this restricted universe is a full benchmark, or that the stochastic asymptotic result from S06-R03 has been independently proven. The test demonstrates why unlabeled and explicit negatives must remain distinct and why evaluation scope and filter convention must be preserved.

## 5. Executed finite evidence

Node.js-compatible deterministic JavaScript, no external dependencies, no RNG, executed in the available tool runtime. Replay includes all fixtures, exact evidence ledger and controls. The oracle is independently formulated for the declared manifest, not independent review of a real repository or real physical model.

```js
function replayS06(){
 const ok=(x,m)=>{if(!x)throw Error(m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),key=(a,b)=>a+"|"+b;
 const g=[
 {name:"software",entities:["A","B","C","D","E","F","G"],tag:"t",direct:[["A","B"],["B","C"],["A","D"],["D","C"],["E","F"]],tagged:["A","C","G"],train:[["A","B"],["B","C"]],pos:[["A","C"],["D","C"]],neg:[["A","G"],["C","A"],["G","A"]]},
 {name:"scientific-syntax",entities:["a","l","w","v","h","m","r","q"],tag:"t",direct:[["a","l"],["a","w"],["v","a"],["v","h"],["m","v"],["m","r"]],tagged:["m","l","q"],train:[["a","l"],["v","a"]],pos:[["v","l"],["m","a"],["a","w"],["m","v"]],neg:[["m","q"],["q","m"],["l","m"]]}
 ];
 const rules=[
 {id:"R1",body:[["direct","x","y"]],head:["+","x","y"]},
 {id:"R2",body:[["direct","x","z"],["direct","z","y"]],head:["+","x","y"]},
 {id:"R3",body:[["tag","x","z"],["tag","y","z"]],head:["+","x","y"]},
 {id:"R4",body:[["direct","x","z"],["direct","z","y"]],head:["-","x","y"]},
 {id:"R5",body:[["dynamicObservation","x","y"]],head:["+","x","y"]}
 ];
 const facts=d=>[...d.direct.map(x=>["direct",...x]),...d.tagged.map(x=>["tag",x,d.tag]),...d.train.map(x=>["dep",...x])];
 function* matches(rule,fs,i=0,b={},w=[]){
  if(i===rule.body.length){
   // Research grammar: different variables bind different entities (declared object-identity constraint).
   if(new Set(Object.values(b)).size===Object.values(b).length)yield {b,w};
   return;
  }
  const [p,x,y]=rule.body[i];
  for(const f of fs){if(f[0]!==p)continue;const c={...b};let valid=true;
   for(const [v,a] of [[x,f[1]],[y,f[2]]]){if(Object.hasOwn(c,v)&&c[v]!==a){valid=false;break}c[v]=a;}
   if(valid)yield* matches(rule,fs,i+1,c,[...w,f]);
  }
 }
 function generate(d,cap){
  const apps=[];const fs=facts(d);
  for(const r of rules)for(const {b,w} of matches(r,fs)){
   const [sign,x,y]=r.head,a=b[x],c=b[y];ok(d.entities.includes(a)&&d.entities.includes(c),"typed grounded endpoints");
   apps.push({rule:r.id,sign,a,b:c,body:w,substitution:b});
   if(apps.length>=cap)return {status:"CUTOFF",apps};
  }
  return {status:"COMPLETE",apps};
 }
 // Independent source-manifest oracle: graph closure via BFS, not candidate joins.
 // The manifest is stipulated, not extracted from real code or equations by this fixture.
 function reaches(d,a,b){
  const visited=new Set(),q=d.direct.filter(e=>e[0]===a).map(e=>e[1]);
  while(q.length){const v=q.shift();if(v===b)return true;if(visited.has(v))continue;visited.add(v);for(const [x,y] of d.direct)if(x===v)q.push(y)}
  return false;
 }
 function review(d,run){
  const train=new Set(d.train.map(x=>key(...x))),pos=new Set(d.pos.map(x=>key(...x))),neg=new Set(d.neg.map(x=>key(...x)));
  for(const [a,b] of [...d.train,...d.pos])ok(reaches(d,a,b),"reviewed positive oracle disagreement");
  for(const [a,b] of d.neg)ok(!reaches(d,a,b),"explicit negative oracle disagreement");
  const map=new Map();
  for(const a of run.apps){
   const k=key(a.a,a.b),id=a.sign+"|"+k;
   const positive=train.has(k)||pos.has(k),negative=neg.has(k);
   const verdict=a.sign==="+"?(train.has(k)?"TRAINING_MATCH":pos.has(k)?"SUPPORTED_HYPOTHESIS":negative?"REFUTED":"UNKNOWN"):(positive?"REFUTED":negative?"SUPPORTED_HYPOTHESIS":"UNKNOWN");
   if(!map.has(id))map.set(id,{sign:a.sign,a:a.a,b:a.b,verdict,offlineTruth:a.sign==="+"?reaches(d,a.a,a.b):!reaches(d,a.a,a.b),origins:[]});
   map.get(id).origins.push({rule:a.rule,body:a.body,substitution:a.substitution});
  }
  const entries=[...map.values()],stats={};
  for(const r of rules){
   const a=run.apps.filter(x=>x.rule===r.id),heads=[...new Set(a.map(x=>key(x.a,x.b)))];
   const sign=r.head[0],hits=heads.filter(k=>sign==="+"&&train.has(k)).length;
   const trueHeads=[...new Set(a.filter(x=>sign==="+"?reaches(d,x.a,x.b):!reaches(d,x.a,x.b)).map(x=>key(x.a,x.b)))].length;
   stats[r.id]={bodyApplications:a.length,distinctHeads:heads.length,trainingHits:hits,observedRatio:heads.length?hits/heads.length:null,offlineTrueRatio:heads.length?trueHeads/heads.length:null};
   ok(hits<=trueHeads,"sound observed support bound");
  }
  const conflicts=entries.filter(a=>a.sign==="+"&&map.has("-|"+key(a.a,a.b))).map(a=>key(a.a,a.b));
  const counts=entries.reduce((a,e)=>(a[e.verdict]=(a[e.verdict]||0)+1,a),{});
  return {entries,stats,conflicts,counts};
 }
 const runs=g.map(d=>{const full=generate(d,22),cut=generate(d,2);ok(full.status==="COMPLETE","full grammar exceeded preallocated budget");return {d,full,cut,review:review(d,full)}});
 const [s,f]=runs;
 const entry=(r,sign,a,b)=>r.review.entries.find(x=>x.sign===sign&&x.a===a&&x.b===b);
 // Explicit finite ranking reversal, one declared three-entity evaluation universe.
 const sparse=["C"],complete=["C","D"],rankA=["D","C","G"],rankB=["C","G","D"];
 function mrr(order,answers){return answers.reduce((sum,t)=>sum+1/(1+order.slice(0,order.indexOf(t)).filter(x=>!answers.includes(x)).length),0)/answers.length}
 const ranking={sparseA:mrr(rankA,sparse),sparseB:mrr(rankB,sparse),fullA:mrr(rankA,complete),fullB:mrr(rankB,complete)};
 // Four Boolean valuations in order 00,01,10,11. Recovery: P=p&q, C=p.
 const U=15,p=12,q=10,P=p&q,C=p,H=(U^C)|P,subset=(a,b)=>(a&b)===a;
 const recover=S=>subset(P,S)&&(C&S)===P,independent=S=>!subset(S,C)&&!subset(C,S);
 const grammar=[["P",P],["C",C],["q",q],["C implies P",H],["true",U]];
 const recovery=grammar.map(([expr,S])=>({expr,extent:S,solution:recover(S),independent:recover(S)&&independent(S),trivial:S===P}));
 const allSol=Array.from({length:16},(_,i)=>i).filter(recover),interval=Array.from({length:16},(_,i)=>i).filter(x=>subset(P,x)&&subset(x,H));
 // Missing result under declared toy fault model: O=a OR b. No assumption of exclusivity.
 const a=p,b=q,O=a|b,alternatives=[a,b];
 const abductive=alternatives.map((h,i)=>({name:i===0?"import-resolution failure":"stale artifact",nonvacuous:h!==0,sufficient:subset(h,O),necessary:subset(O,h)}));
 const observationWorlds=[1,2,3].map(i=>({a:!!(a&(1<<i)),b:!!(b&(1<<i))}));
 const controls={
 C01_caps:runs.every(r=>r.d.entities.length+1<=12&&facts(r.d).length+r.d.pos.length+r.d.neg.length<=30&&r.full.apps.length+r.cut.apps.length<=24)&&rules.length<=12&&rules.every(r=>r.body.length<=2),
 C02_seed_and_projection:s.review.stats.R1.trainingHits===2&&s.review.stats.R2.bodyApplications===2&&s.review.stats.R2.distinctHeads===1&&entry(s,"+","A","C").verdict==="SUPPORTED_HYPOTHESIS",
 C03_spurious_tag:entry(s,"+","A","G").verdict==="REFUTED"&&entry(f,"+","m","q").verdict==="REFUTED",
 C04_conflicting_rules:s.review.conflicts.includes("A|C")&&entry(s,"-","A","C").verdict==="REFUTED"&&entry(s,"+","A","C").origins.some(x=>x.rule==="R2"),
 C05_hidden_true:entry(s,"+","A","D").verdict==="UNKNOWN"&&entry(s,"+","A","D").offlineTruth,
 C06_unknown_not_negative:entry(f,"+","m","l").verdict==="UNKNOWN"&&entry(f,"+","m","l").offlineTruth&&entry(f,"+","l","q").verdict==="UNKNOWN"&&!entry(f,"+","l","q").offlineTruth,
 C07_unsupported_rule:runs.every(r=>r.review.stats.R5.bodyApplications===0&&r.review.stats.R5.observedRatio===null),
 C08_budget_stop:runs.every(r=>r.cut.status==="CUTOFF"&&r.cut.apps.length===2)&&!s.cut.apps.some(x=>x.a==="A"&&x.b==="C")&&reaches(s.d,"A","C"),
 C09_owa_ranking:reaches(s.d,"A","C")&&reaches(s.d,"A","D")&&!reaches(s.d,"A","G")&&ranking.sparseA===0.5&&ranking.sparseB===1&&ranking.fullA===1&&ranking.fullB===0.75,
 C10_recovery:subset(P,C)&&eq(allSol,interval)&&allSol.length===4&&eq(recovery.filter(x=>x.solution).map(x=>x.expr),["P","q","C implies P"])&&recovery.filter(x=>x.independent).length===2&&!recover(C)&&!recover(U),
 C11_abduction:abductive.every(x=>x.nonvacuous&&x.sufficient&&!x.necessary)&&observationWorlds.length===3&&observationWorlds.filter(x=>x.a).length===2&&new Set(observationWorlds.map(x=>JSON.stringify([x.a,x.b]))).size===3,
 C12_ledger_preserves_witnesses:runs.every(r=>r.review.entries.every(e=>e.origins.length>0&&r.d.entities.includes(e.a)&&r.d.entities.includes(e.b)&&["TRAINING_MATCH","SUPPORTED_HYPOTHESIS","REFUTED","UNKNOWN"].includes(e.verdict)))
 };
 ok(Object.values(controls).every(Boolean),"control failure "+JSON.stringify(controls));
 return {profiles:runs.map(r=>({name:r.d.name,nodes:r.d.entities.length+1,assertionsIncludingLabels:facts(r.d).length+r.d.pos.length+r.d.neg.length,applications:r.full.apps.length,cutoffApplications:r.cut.apps.length,combined:r.full.apps.length+r.cut.apps.length,stats:r.review.stats,counts:r.review.counts,conflicts:r.review.conflicts,entries:r.review.entries,cutoff:r.cut.status})),ranking,recovery,allRecoveryExtents:allSol,abductive,observationWorlds,controls};
}
console.log(JSON.stringify(replayS06(),null,2));
```

Actual result summary (full ledger including body witnesses and substitutions is returned by replay):
```json
{
  "profiles": [
    {
      "name": "software",
      "nodes": 8,
      "assertionsIncludingLabels": 15,
      "applications": 15,
      "cutoffApplications": 2,
      "combined": 17,
      "stats": {
        "R1": {
          "bodyApplications": 5,
          "distinctHeads": 5,
          "trainingHits": 2,
          "observedRatio": 0.4,
          "offlineTrueRatio": 1
        },
        "R2": {
          "bodyApplications": 2,
          "distinctHeads": 1,
          "trainingHits": 0,
          "observedRatio": 0,
          "offlineTrueRatio": 1
        },
        "R3": {
          "bodyApplications": 6,
          "distinctHeads": 6,
          "trainingHits": 0,
          "observedRatio": 0,
          "offlineTrueRatio": 0.16666666666666666
        },
        "R4": {
          "bodyApplications": 2,
          "distinctHeads": 1,
          "trainingHits": 0,
          "observedRatio": 0,
          "offlineTrueRatio": 0
        },
        "R5": {
          "bodyApplications": 0,
          "distinctHeads": 0,
          "trainingHits": 0,
          "observedRatio": null,
          "offlineTrueRatio": null
        }
      },
      "counts": {
        "TRAINING_MATCH": 2,
        "UNKNOWN": 4,
        "SUPPORTED_HYPOTHESIS": 2,
        "REFUTED": 4
      },
      "conflicts": [
        "A|C"
      ],
      "cutoff": "CUTOFF"
    },
    {
      "name": "scientific-syntax",
      "nodes": 9,
      "assertionsIncludingLabels": 18,
      "applications": 20,
      "cutoffApplications": 2,
      "combined": 22,
      "stats": {
        "R1": {
          "bodyApplications": 6,
          "distinctHeads": 6,
          "trainingHits": 2,
          "observedRatio": 0.3333333333333333,
          "offlineTrueRatio": 1
        },
        "R2": {
          "bodyApplications": 4,
          "distinctHeads": 4,
          "trainingHits": 0,
          "observedRatio": 0,
          "offlineTrueRatio": 1
        },
        "R3": {
          "bodyApplications": 6,
          "distinctHeads": 6,
          "trainingHits": 0,
          "observedRatio": 0,
          "offlineTrueRatio": 0.16666666666666666
        },
        "R4": {
          "bodyApplications": 4,
          "distinctHeads": 4,
          "trainingHits": 0,
          "observedRatio": 0,
          "offlineTrueRatio": 0
        },
        "R5": {
          "bodyApplications": 0,
          "distinctHeads": 0,
          "trainingHits": 0,
          "observedRatio": null,
          "offlineTrueRatio": null
        }
      },
      "counts": {
        "TRAINING_MATCH": 2,
        "SUPPORTED_HYPOTHESIS": 4,
        "UNKNOWN": 9,
        "REFUTED": 5
      },
      "conflicts": [
        "v|l",
        "v|w",
        "m|a",
        "m|h"
      ],
      "cutoff": "CUTOFF"
    }
  ],
  "ranking": {
    "sparseA": 0.5,
    "sparseB": 1,
    "fullA": 1,
    "fullB": 0.75
  },
  "recovery": [
    {
      "expr": "P",
      "extent": 8,
      "solution": true,
      "independent": false,
      "trivial": true
    },
    {
      "expr": "C",
      "extent": 12,
      "solution": false,
      "independent": false,
      "trivial": false
    },
    {
      "expr": "q",
      "extent": 10,
      "solution": true,
      "independent": true,
      "trivial": false
    },
    {
      "expr": "C implies P",
      "extent": 11,
      "solution": true,
      "independent": true,
      "trivial": false
    },
    {
      "expr": "true",
      "extent": 15,
      "solution": false,
      "independent": false,
      "trivial": false
    }
  ],
  "allRecoveryExtents": [
    8,
    9,
    10,
    11
  ],
  "abductive": [
    {
      "name": "import-resolution failure",
      "nonvacuous": true,
      "sufficient": true,
      "necessary": false
    },
    {
      "name": "stale artifact",
      "nonvacuous": true,
      "sufficient": true,
      "necessary": false
    }
  ],
  "observationWorlds": [
    {
      "a": false,
      "b": true
    },
    {
      "a": true,
      "b": false
    },
    {
      "a": true,
      "b": true
    }
  ],
  "controls": {
    "C01_caps": true,
    "C02_seed_and_projection": true,
    "C03_spurious_tag": true,
    "C04_conflicting_rules": true,
    "C05_hidden_true": true,
    "C06_unknown_not_negative": true,
    "C07_unsupported_rule": true,
    "C08_budget_stop": true,
    "C09_owa_ranking": true,
    "C10_recovery": true,
    "C11_abduction": true,
    "C12_ledger_preserves_witnesses": true
  }
}
```

## 6. MF delta, transfer and residuals

Five distinct PENDING candidates MF-A-0096..0100; existing 95 atomic candidates and 452 historical groups unchanged. Reuse MF-A-0009/0014/0021/0023/0025/0028/0037/0038/0069/0070/0079, SKG16 MF-A-0081..0091 and S05 MF-A-0092..0095 without treating them as qualified. Recovery interval and restricted grammar are atomic refinements of grouped MF-20-01/07; abduction/discrimination relates to MF-21-07/08/09; projected observed fraction and sparse ranking reversal preserve counting and epistemic scope. No proof quota or promotion.

Candidate research architecture: exact typed source/rule grammar → grounded candidate and immutable origins → independent evidence/objection and coverage receipts → conditional hypothesis status → existing B1–B3 and consumer authority gate. A statistical SKG proposal can be another candidate source, not a required new algorithm or parallel evidence ledger. Compare suitability and declared semantics, not backend performance. OI-15 Review VII–VIII/C4/C8 and GLB-OI-43–60 remain documented reuse references, not verified current implementation correspondence. General causal inference/abduction, inductive rule learning beyond fixed grammar, representative open-world evaluation and actual extraction/consumer correspondence retained under CRB-003/004/005, MRB-004/005/010 where applicable; no new package, official OI or waived necessary obligations. No automatic transfer to scientific content outside the future Supervisor.

**ACCEPTED_WITHIN_SCOPE:** exactly three R5 core targeted source examinations with documented limitations, five templates, two fixed graphs within all R5 caps, two rounds per graph, 12 named controls, finite exact recovery and two nonvacuous competing explanations; five new pending atomic records. All unresolved source-proof and actual consumer obligations remain pending. No new corpus, production implementation, official OI, S00, independent qualification or backend adoption. S09 is next in the R5 sequence on owner continuation; stop at S06.
