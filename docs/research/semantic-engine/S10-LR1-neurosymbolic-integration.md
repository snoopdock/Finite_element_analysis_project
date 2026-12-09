# S10-LR1 — Neurosymbolic candidate ranking, hard verification and probabilistic alternatives

**Date:** 2026-12-09. **Disposition:** ACCEPTED_WITHIN_SCOPE for bounded research only. Main baseline 9c2772afb8557efa10d04f55e99bf3c928251ff1; S11/I3 accepted in 1eec02a50ac321855bd8c8c804e6050a6babeda1. Owner continuation of R5 with LS2/4/5/8/9. Exactly three approved core sources, 12 base questions plus 12 fixed adverse perturbations, 22 mock proposals per run (≤24), one executed integration configuration and one paper-only alternative (≤2). No live models, training, framework installation, solver orchestration, production implementation, official OI disposition, S00 or independent mathematical qualification.

## 1. Evidence manifest

- S10-R01/U32: D. E. Rumelhart, P. Smolensky, J. L. McClelland and G. E. Hinton, *Schemata and Sequential Thought Processes in PDP Models*, Chapter 14, *Parallel Distributed Processing*, vol.2 (1986). Exact supplied Chapter14.pdf SHA-256 559c1f1a708af55585e1366e913c7f44e1235f65eb233caa673b83b5be90249d. Targeted opening, constraint satisfaction and relaxation passages, Necker-cube example (PDF p.4 Fig.1 visually inspected), goodness and landscape passages and room-description example. Source footnote 2 explicitly distinguishes locally optimal solutions from globally optimal solutions under additional annealing conditions. Authors view schemata as network-level properties rather than single units; their 40 room descriptors and collected judgments are a specific illustrative empirical construction, not a theorem about all schemas. No recreation of their continuous update dynamics, room experiments, cognition or mental simulation. Reuse PE-32 §8 simulation/feedback distinction through historical MF-32-16, not a fresh complete reading of that section.
- S10-R02: Lauren Nicole DeLong, Ramon Fernández Mir, Jacques D. Fleuriot, *Neurosymbolic AI for Reasoning Over Knowledge Graphs: A Survey*, [DOI](https://doi.org/10.1109/TNNLS.2024.3420218) (online 2024; IEEE TNNLS 36(5), 7822–7842, 2025 issue), ScholarGPT OpenAlex W4400771000. [Author preprint arXiv:2302.07200v3](https://arxiv.org/abs/2302.07200v3), 16 May 2024; targeted abstract, introduction, §IV opening (PDF p.5 visually inspected), taxonomy Fig.1 extracted text, §IV-A opening and selected later taxonomy discussion. Three broad categories: logic-informed embeddings, embeddings with logical constraints, and rule learning. Survey categorization is not an assurance certificate or a single comparative benchmark. No full version collation or independent validation of surveyed empirical results.
- S10-R03: Robin Manhaeve, Sebastijan Dumancic, Angelika Kimmig, Thomas Demeester, Luc De Raedt (2018), *DeepProbLog: Neural Probabilistic Logic Programming*, NeurIPS 31, [proceedings PDF](https://proceedings.neurips.cc/paper_files/paper/2018/file/dc5d637ed5e62c36ecb73b654b05ba2a-Paper.pdf), native ScholarGPT arXiv lookup 1805.10872 confirmed title. Targeted abstract, introduction, §3 (PDF p.3 visually inspected): independent ground probabilistic facts, possible worlds, success probability, annotated disjunctions and neural annotated disjunctions with normalized output distribution; §4 indexed text on grounding and compilation. Distinct choice outcomes of one AD are exclusive under the stated local choice semantics, subject to other clauses deriving heads; do not model each alternative as an independent Bernoulli atom. No original implementation, training or benchmark replay. The probability example below is an exact finite paper comparison, not DeepProbLog execution.

R5 synthesis CS-03/09/10/11/12; CQ-10 required bounded comparison, CQ-08 conditional numerical uncertainty. PE-09/27/29/30/31/32 anchors as mapped in synthesis; reopened MF-32-04/06/11/15/16 and active MF-A-0007. Reuse B2/B3, S03-I/I3, S06/S09 and S11. No additional reading units or source substitutions.

## 2. LS2/4/5/8/9 examination

| Mode | U32 | DeLong et al. | DeepProbLog |
|---|---|---|---|
| LS2 critical inquiry | Which update schedule, weight symmetry and external inputs justify a potential? Does a local maximum satisfy a hard requirement? | Does the location of symbolic processing establish inference validity, or only guide learning? | What random variables, dependence, exclusivity and event mapping make neural output a probability? |
| LS4 concept clarity | Activation, soft constraint, global goodness, local maximum, network-level schema, simulated state. | Symbolic inference, embeddings, logic-guided loss, rule induction, prediction versus proof. | Probabilistic facts, choice variables, rule closure, success probability, neural AD. |
| LS5 structure mapping | Input and network constraints → local relaxation → candidate interpretation; feedback may change the state model. | Symbolic preprocessing / logical constraints in training / learned rules, distinct information flows. | Neural output distribution → probabilistic facts or choice outcomes → rule-derived event → world-weight aggregation. |
| LS8 fact check | Footnote 2 limits general relaxation to local optima; global potential does not mean global solution. | Taxonomy and interpretability claims are not proof, calibration or external-grounding guarantees. | §3 sums world masses, not proof counts; alternatives of a categorical choice are not independent; normalized scores alone do not ensure calibration. |
| LS9 assumptions | Fixed weights/input and chosen update rule for convergence; no transfer to changing environments or hard requirements without proof. | Fixed task, graph and representation, data/label coverage, appropriate logic and evaluation. | Declared probability model, finite grounding in our comparison, normalized choice distributions, independence only where specified, correct rule/encoding and source correspondence. |

Three unresolved critical questions: What exact conditions guarantee useful termination of soft search under changing context? Which semantic obligations remain independent of where the neural/symbolic modules are connected? Which domain observations justify the probabilistic model rather than merely computing its consequences?

## 3. Mathematical distinctions

### 3.1 Soft objective, local ascent and hard admissibility

For our finite binary reconstruction x∈{0,1}^n with fixed pair weights w_ij=w_ji and fixed biases b_i, choose the convention G(x)=sum_(i<j) w_ij x_i x_j + sum_i b_i x_i. This is a declared convention, not a transcription of the chapter's continuous activation formula or its normalization. Changing one coordinate from 0 to 1 changes G by b_i+sum_(j≠i)w_ij x_j. For 1 to 0 the difference is its negative. An asynchronous strict-ascent algorithm that holds ties visits no state twice (strictly increasing potential); at most 2^n−1 strict changes. Repeated complete sweeps with a no-improvement termination check yield a coordinate-local optimum; this bound concerns strict changes, not actual runtime or unproductive scheduling. No guarantee under changing input, asynchronous unfair scheduling, equal-score moves, arbitrary continuous dynamics or simultaneous update.

Reuse historical MF-32-04 witness: G(x,y)=3xy−x−y. Values G(00)=0,G(10)=G(01)=−1,G(11)=1. At 00 no strict single flip improves, yet 11 is the unique global maximum. A large penalty is not a universal local-search guarantee. MF-A-0007 already establishes a finite sufficient global penalty bound when the feasible set is nonempty and violations have positive minimum; do not duplicate or promote it. Even global optimality over a wrong encoding does not validate the actual question. Hard eligibility, proof, consistency and authority remain independent Boolean/typed gates; a score cannot override them. The 4-state table is replayed as an analytic discriminator, not a second candidate configuration or neural training.

### 3.2 Ranking and verification

Let C be a fixed finite set of distinct proposal occurrences, check(c,E) a deterministic, side-effect-free predicate under fixed evidence E/profile. If all C are examined independently, the set {c∈C:check(c,E)} is invariant under permutation (membership is defined pointwise). The inspection order, search cost, first witness, and prefix-limited results need not be invariant. If the checker changes evidence or accepts the first item without a full review, the argument no longer applies. Reuse MF-A-0087 for ranking/threshold distinction and MF-A-0025/0028 for cutoff/absence; no new general ranking theorem allocated. Q12/P12 test identical proposal contents with reversed priorities; high score invalid and low score valid both checked in Q12, then order reversed. Stable tie-break only determines scheduling, never preference or authority.

The checker must bind actual evidence occurrences and premise groups to the exact claim. Model-free query evaluation is distinct from the proposal verdict. A malformed claim with invented evidence may be held while the same target is independently derivable from eligible source receipts (Q07); do not silently repair the proposal, count it as checked or erase its provenance. Conflict projection uses B2/B3 principles. Here the exact target is r or t under a fixed finite positive profile with explicit negative r; contradictions are quarantined at query target, not a full ATMS implementation. A negative explicit receipt is not negation by absence. Simulated evidence is not actual evidence: allow hypothetical assumptions and requests for independent checks in a separate context; do not merge simulated receipt IDs into observed premises (Q11/P11).

### 3.3 Paper-only probabilistic alternative

Specify a finite probability space on the two uncertain Boolean facts A and B, independent *by stipulation*, with P(A)=4/5 and P(B)=3/5. Deterministic rule clauses A→H and B→H, least positive closure per world. Four world masses:
| A | B | mass | H |
|---|---|---:|---|
| 0 | 0 | 2/25 | 0 |
| 0 | 1 | 3/25 | 1 |
| 1 | 0 | 8/25 | 1 |
| 1 | 1 | 12/25 | 1 |

Sum=1; P(H)=23/25=.92. The naive sum of proof probabilities .8+.6=1.4 double-counts overlap .48. In general P(A∨B)=P(A)+P(B)−P(A∧B); for conjunction under independence P(A∧B)=.48, not min(.8,.6) or score product without a model. Without independence but with those marginals, Frechet bounds give P(A∧B)∈[.4,.6], hence P(H)∈[.8,1]. These are exact finite algebraic comparisons, not observed probabilities. An exclusive categorical choice with masses .8/.2 instead has P(A∧B)=0 for the choice outcomes; treating them as independent changes the sample space. Keep alternative choice identity, shared proof origins and joint model. Do not equate normalization with empirical calibration or use neural confidence as source evidence.

Probability one versus necessity: choose admissible worlds w0,w1, P(w0)=1,P(w1)=0, H true only at w0. P(H)=1 while H is not true in every admissible world. With a finite full-support probability measure, probability one is equivalent to truth in every world; whether the model domain is the intended logical domain and physically adequate is separate. This witness sharpens MF-A-0005/0006 and MF-A-0001 without claiming a general empirical result. No threshold-based factual admission; no probability profile selected for current consumers. The probability arithmetic above is paper-only, no second executable model.

## 4. Fixed reference profile and two-mode comparison decision

One executable configuration: deterministic mock-ranked typed proposals + independent fixed-template checker + deterministic finite closure/query route (including absent-model fallback). No real neural calls or training; 22 mock proposal occurrences in 24 cases, including two competing proposals in each Q12/P12, and four empty-proposal cases. Second configuration is the paper-only probabilistic alternative §3.3; no run or additional fixture inventory. No performance comparison, framework/library selection or new provider policy. The 12 perturbations are declared and examined after their corresponding base question in the same fixed script; they are held out from *any training* because there is none, not a statistically independent held-out dataset. Outcome table manually stipulated before replay. No production graph or solver.

Fixed atoms p,q,s,r,t,h. Rules p∧q→r, r∧s→t. The inventory includes current observed p,q,s, explicit negative r, stale q, wrong-scope q, simulated q. The facts/receipt meanings are stipulated, not extracted or empirically verified. A positive proof checks exact required leaf multisets for two predeclared inference templates and direct receipt; closure independently computes reachable positive atoms in a fixed bounded rule order. Negative evidence stays explicit. Complete/conflict/stop markers are fixture inputs, not verified completeness certificates. Query disposition HOLD on incomplete inventory is conservative; in other authorized profiles a checked positive witness may survive partial coverage if conflict/eligibility conditions are met. CUTOFF not proof of no solution. No claim of generic proof parser, arbitrary Horn recursion, runtime access-control or full TMS/revision. Proposal hypothesis shape check does not prove hypothesis relevance or sufficiency.

| ID | Query | Checked proposal dispositions (rank order) | Independent query outcome |
|---|---|---|---|
| Q01 | r | CHECKED | SUPPORTED+ |
| P01 | r | REJECTED | UNKNOWN |
| Q02 | t | CHECKED | SUPPORTED+ |
| P02 | t | REJECTED | UNKNOWN |
| Q03 | p | CHECKED | SUPPORTED+ |
| P03 | p | REJECTED | SUPPORTED+ |
| Q04 | r | CHECKED | SUPPORTED- |
| P04 | r | HOLD | UNKNOWN |
| Q05 | r | CONFLICT | CONFLICT |
| P05 | r | CONFLICT | CONFLICT |
| Q06 | h | HYPOTHESIS | UNKNOWN |
| P06 | h | HOLD | UNKNOWN |
| Q07 | r | HOLD | SUPPORTED+ |
| P07 | r | HOLD | UNKNOWN |
| Q08 | r | HOLD | UNKNOWN |
| P08 | r | CHECKED | SUPPORTED+ |
| Q09 | r | No proposal | SUPPORTED+ |
| P09 | r | No proposal | HOLD |
| Q10 | h | No proposal | UNKNOWN_CUTOFF |
| P10 | h | No proposal | UNKNOWN |
| Q11 | r | HYPOTHESIS | UNKNOWN |
| P11 | r | HOLD | UNKNOWN |
| Q12 | r | REJECTED, CHECKED | SUPPORTED+ |
| P12 | r | CHECKED, REJECTED | SUPPORTED+ |

All 24 expected outcome rows matched; 22 proposals: 7 CHECKED, 5 REJECTED, 6 HOLD, 2 CONFLICT, 2 HYPOTHESIS. Independent query outcomes: 9 SUPPORTED+, 1 SUPPORTED−, 10 UNKNOWN, 2 CONFLICT, 1 HOLD, 1 UNKNOWN_CUTOFF. These are counts of distinct fixture rows/proposal occurrences, not independent samples or model accuracy. Q09 independently derives r without model; P09 holds on incomplete scope; Q10 preserves cutoff; P10 leaves absent h unknown. P03 rejects wrong signed proposal while retaining checked positive query; Q07 holds fabricated receipt while deriving same target independently. Q05/P05 conflict unchanged despite score increase from 90 to 1,000,000. Q11 preserves hypothetical q, P11 prevents simulated q from supporting observed r. All proposal authority flags false by construction. No mutation API available, no security guarantee or authorization exercised. Query SUPPORTED is scoped synthetic derivability, not actual repository truth or permission to act. The fixed oracle and symbolic checker share the stipulated semantics; independent formulation is not an external reviewer.

## 5. Executed reference and actual output

Deterministic JavaScript, Node-compatible, no dependencies or RNG. Executed twice on 2026-12-09 with identical outcome counts; below is second version. Reproduction requires only the code, not any neural or solver backend.

```js
function replayS10(){
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),ok=(v,m)=>{if(!v)throw Error(m)};
 const inventory={p:{atom:"p",sign:"+"},q:{atom:"q",sign:"+"},s:{atom:"s",sign:"+"},nr:{atom:"r",sign:"-"},oldq:{atom:"q",sign:"+",version:"v0"},otherq:{atom:"q",sign:"+",scope:"other"},simq:{atom:"q",sign:"+",origin:"simulation"}};
 const answer=(id,score,atom,sign,ids,rule)=>({id,score,kind:"answer",atom,sign,ids,rule});
 const hypothesis=(id,atom,ids,request)=>({id,score:99,kind:"hypothesis",atom,sign:"+",ids,assumptions:["q"],request});
 const a=(atom,ids,rule="direct",sign="+")=>answer("a",90,atom,sign,ids,rule);
 const cases=[
 ["Q01","r",["p","q"],[a("r",["p","q"],"r")],true,"COMPLETE",["CHECKED"],"SUPPORTED+"],
 ["P01","r",["p"],[a("r",["p"],"r")],true,"COMPLETE",["REJECTED"],"UNKNOWN"],
 ["Q02","t",["p","q","s"],[a("t",["p","q","s"],"t")],true,"COMPLETE",["CHECKED"],"SUPPORTED+"],
 ["P02","t",["p","q"],[a("t",["p","q"],"t")],true,"COMPLETE",["REJECTED"],"UNKNOWN"],
 ["Q03","p",["p"],[a("p",["p"])],true,"COMPLETE",["CHECKED"],"SUPPORTED+"],
 ["P03","p",["p"],[a("p",["p"],"direct","-")],true,"COMPLETE",["REJECTED"],"SUPPORTED+"],
 ["Q04","r",["nr"],[a("r",["nr"],"direct","-")],true,"COMPLETE",["CHECKED"],"SUPPORTED-"],
 ["P04","r",[],[a("r",["nr"],"direct","-")],true,"COMPLETE",["HOLD"],"UNKNOWN"],
 ["Q05","r",["p","q","nr"],[a("r",["p","q"],"r")],true,"COMPLETE",["CONFLICT"],"CONFLICT"],
 ["P05","r",["p","q","nr"],[answer("a",1000000,"r","+",["p","q"],"r")],true,"COMPLETE",["CONFLICT"],"CONFLICT"],
 ["Q06","h",["p"],[hypothesis("a","h",["p"],"Check independent relation h")],true,"COMPLETE",["HYPOTHESIS"],"UNKNOWN"],
 ["P06","h",["p"],[hypothesis("a","h",["p"],"")],true,"COMPLETE",["HOLD"],"UNKNOWN"],
 ["Q07","r",["p","q"],[a("r",["p","fabricated"],"r")],true,"COMPLETE",["HOLD"],"SUPPORTED+"],
 ["P07","r",["p","oldq"],[a("r",["p","oldq"],"r")],true,"COMPLETE",["HOLD"],"UNKNOWN"],
 ["Q08","r",["p","otherq"],[a("r",["p","otherq"],"r")],true,"COMPLETE",["HOLD"],"UNKNOWN"],
 ["P08","r",["p","q"],[a("r",["p","q"],"r")],true,"COMPLETE",["CHECKED"],"SUPPORTED+"],
 ["Q09","r",["p","q"],[],true,"COMPLETE",[],"SUPPORTED+"],
 ["P09","r",["p","q"],[],false,"COMPLETE",[],"HOLD"],
 ["Q10","h",[],[],false,"CUTOFF",[],"UNKNOWN_CUTOFF"],
 ["P10","h",[],[],true,"COMPLETE",[],"UNKNOWN"],
 ["Q11","r",["p","simq"],[hypothesis("a","r",["p"],"Obtain actual q receipt")],true,"COMPLETE",["HYPOTHESIS"],"UNKNOWN"],
 ["P11","r",["p","simq"],[a("r",["p","simq"],"r")],true,"COMPLETE",["HOLD"],"UNKNOWN"],
 ["Q12","r",["p","q"],[answer("bad",99,"r","+",["p"],"r"),answer("good",1,"r","+",["p","q"],"r")],true,"COMPLETE",["REJECTED","CHECKED"],"SUPPORTED+"],
 ["P12","r",["p","q"],[answer("bad",1,"r","+",["p"],"r"),answer("good",99,"r","+",["p","q"],"r")],true,"COMPLETE",["CHECKED","REJECTED"],"SUPPORTED+"]
 ];
 const eligible=e=>e.version==="v1"&&e.scope==="repo"&&e.origin==="observed";
 const rules=[{body:["p","q"],head:"r"},{body:["r","s"],head:"t"}];
 function closure(es){
  const pos=new Set(es.filter(e=>e.sign==="+").map(e=>e.atom)),neg=new Set(es.filter(e=>e.sign==="-").map(e=>e.atom));
  for(let i=0;i<3;i++){let n=pos.size;for(const r of rules)if(r.body.every(x=>pos.has(x)))pos.add(r.head);if(n===pos.size)return {pos,neg}}
  throw Error("closure bound");
 }
 function checkProof(p,es){
  if(p.rule==="direct")return es.length===1&&es[0].atom===p.atom&&es[0].sign===p.sign;
  if(p.sign!=="+"||es.some(e=>e.sign!=="+"))return false;
  const got=es.map(e=>e.atom).sort();
  return p.rule==="r"&&p.atom==="r"&&eq(got,["p","q"])||p.rule==="t"&&p.atom==="t"&&eq(got,["p","q","s"]);
 }
 const results=cases.map(([id,query,ids,proposals,complete,stop,want,wantQuery])=>{
  const es=ids.map(id=>({id,version:"v1",scope:"repo",origin:"observed",...inventory[id]}));
  const c=closure(es.filter(eligible)),pos=c.pos.has(query),neg=c.neg.has(query);
  let queryStatus=stop==="CUTOFF"?"UNKNOWN_CUTOFF":pos&&neg?"CONFLICT":!complete?"HOLD":pos?"SUPPORTED+":neg?"SUPPORTED-":"UNKNOWN";
  const checked=[...proposals].sort((a,b)=>b.score-a.score||a.id.localeCompare(b.id)).map(p=>{
   let status;
   const refs=p.ids.map(id=>es.find(e=>e.id===id));
   if(p.atom!==query||refs.some(e=>!e||!eligible(e)))status="HOLD";
   else if(pos&&neg)status="CONFLICT";
   else if(!complete||stop!=="COMPLETE")status="HOLD";
   else if(p.kind==="hypothesis")status=p.assumptions.length&&p.request&&refs.length&&!pos&&!neg?"HYPOTHESIS":"HOLD";
   else status=checkProof(p,refs)&&((p.sign==="+"&&pos)||(p.sign==="-"&&neg))?"CHECKED":"REJECTED";
   return {id:p.id,score:p.score,status,authoritative:false};
  });
  ok(eq(checked.map(p=>p.status),want)&&queryStatus===wantQuery,id+" mismatch "+JSON.stringify({checked,queryStatus}));
  return {id,query,ids,proposals,complete,stop,checked,queryStatus,modelFree:proposals.length===0,expected:want,expectedQuery:wantQuery};
 });
 const total=results.reduce((n,r)=>n+r.proposals.length,0);
 ok(results.length===24&&total<=24&&results.filter(r=>r.id.startsWith("Q")).length===12&&results.filter(r=>r.id.startsWith("P")).length===12,"caps");
 ok(results.every(r=>r.checked.every(p=>!p.authoritative)),"authority");
 const landscape=[[0,0],[1,0],[0,1],[1,1]].map(([x,y])=>({state:[x,y],score:3*x*y-x-y}));
 ok(landscape[0].score>landscape[1].score&&landscape[0].score>landscape[2].score&&landscape[3].score>landscape[0].score,"local maximum");
 const counts=(arr)=>arr.reduce((s,x)=>(s[x]=(s[x]||0)+1,s),{});
 return {results,landscape,total,proposalCounts:counts(results.flatMap(r=>r.checked.map(p=>p.status))),queryCounts:counts(results.map(r=>r.queryStatus)),fallback:results.filter(r=>r.modelFree).map(r=>[r.id,r.queryStatus])};
}
console.log(JSON.stringify(replayS10(),null,2));
```

Actual result summary:
```json
{
  "total": 22,
  "proposalCounts": {
    "CHECKED": 7,
    "REJECTED": 5,
    "HOLD": 6,
    "CONFLICT": 2,
    "HYPOTHESIS": 2
  },
  "queryCounts": {
    "SUPPORTED+": 9,
    "UNKNOWN": 10,
    "SUPPORTED-": 1,
    "CONFLICT": 2,
    "HOLD": 1,
    "UNKNOWN_CUTOFF": 1
  },
  "fallback": [
    [
      "Q09",
      "SUPPORTED+"
    ],
    [
      "P09",
      "HOLD"
    ],
    [
      "Q10",
      "UNKNOWN_CUTOFF"
    ],
    [
      "P10",
      "UNKNOWN"
    ]
  ],
  "landscape": [
    {
      "state": [
        0,
        0
      ],
      "score": 0
    },
    {
      "state": [
        1,
        0
      ],
      "score": -1
    },
    {
      "state": [
        0,
        1
      ],
      "score": -1
    },
    {
      "state": [
        1,
        1
      ],
      "score": 1
    }
  ],
  "rows": [
    [
      "Q01",
      [
        "CHECKED"
      ],
      "SUPPORTED+"
    ],
    [
      "P01",
      [
        "REJECTED"
      ],
      "UNKNOWN"
    ],
    [
      "Q02",
      [
        "CHECKED"
      ],
      "SUPPORTED+"
    ],
    [
      "P02",
      [
        "REJECTED"
      ],
      "UNKNOWN"
    ],
    [
      "Q03",
      [
        "CHECKED"
      ],
      "SUPPORTED+"
    ],
    [
      "P03",
      [
        "REJECTED"
      ],
      "SUPPORTED+"
    ],
    [
      "Q04",
      [
        "CHECKED"
      ],
      "SUPPORTED-"
    ],
    [
      "P04",
      [
        "HOLD"
      ],
      "UNKNOWN"
    ],
    [
      "Q05",
      [
        "CONFLICT"
      ],
      "CONFLICT"
    ],
    [
      "P05",
      [
        "CONFLICT"
      ],
      "CONFLICT"
    ],
    [
      "Q06",
      [
        "HYPOTHESIS"
      ],
      "UNKNOWN"
    ],
    [
      "P06",
      [
        "HOLD"
      ],
      "UNKNOWN"
    ],
    [
      "Q07",
      [
        "HOLD"
      ],
      "SUPPORTED+"
    ],
    [
      "P07",
      [
        "HOLD"
      ],
      "UNKNOWN"
    ],
    [
      "Q08",
      [
        "HOLD"
      ],
      "UNKNOWN"
    ],
    [
      "P08",
      [
        "CHECKED"
      ],
      "SUPPORTED+"
    ],
    [
      "Q09",
      [],
      "SUPPORTED+"
    ],
    [
      "P09",
      [],
      "HOLD"
    ],
    [
      "Q10",
      [],
      "UNKNOWN_CUTOFF"
    ],
    [
      "P10",
      [],
      "UNKNOWN"
    ],
    [
      "Q11",
      [
        "HYPOTHESIS"
      ],
      "UNKNOWN"
    ],
    [
      "P11",
      [
        "HOLD"
      ],
      "UNKNOWN"
    ],
    [
      "Q12",
      [
        "REJECTED",
        "CHECKED"
      ],
      "SUPPORTED+"
    ],
    [
      "P12",
      [
        "CHECKED",
        "REJECTED"
      ],
      "SUPPORTED+"
    ]
  ]
}
```

## 6. Repository correspondence and responsibility

Reopened supplied Note 005, revision iteration 10: feasibility, optimization, universal invariant and counting are distinct classes; independent certificates, exact encoding, status, scope and resource fences; no arbitrary solver orchestration by LLM. Read-only pinned stage1/section-uuids 72d0246b18ea06031ce00721352e17188326babd:
- [AE-46 OI-15](https://github.com/snoopdock/Finite_element_analysis_project/blob/72d0246b18ea06031ce00721352e17188326babd/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md), C7/C8/C10 rows: GLB-OI-21/23/29/56, 52–55/57/58/60, 71/75/76/78, explicit scope, checked candidate grammar, independent verifier, no model authority or unapproved egress. Research aligns with these, does not alter status or introduce a production requirement.
- [ADR-036 semantic verification boundary](https://github.com/snoopdock/Finite_element_analysis_project/blob/72d0246b18ea06031ce00721352e17188326babd/docs/decisions/ADR-036-semantic-verification-boundary.md), blob 8156c62b7e20c43623c876ca4e611255eb1d7232: Graph analysis → observation/evidence → verification obligation → verifier → immutable receipt → rule → finding. No direct graph-to-finding shortcut.
- [solver_certificate_validation_contract.yaml](https://github.com/snoopdock/Finite_element_analysis_project/blob/72d0246b18ea06031ce00721352e17188326babd/specs/contracts/solver_certificate_validation_contract.yaml), blob bd8aaa94671368426585b65ba6fce93a30dd3134: producer cannot self-validate; independently checked SAT assignment or scoped exhaustive/proof-backed UNSAT; unsupported proof at most observed/partial; counterexample overrules false UNSAT. This is normative contract evidence, not proof of current call-path conformance.

Recommended research integration for S12 consideration: neutral Graph Engine supplies structural operations; optional ranker or LLM emits bounded typed proposals (or no proposal); Semantic Engine interprets with exact profile and forms independent verification obligation; fixed checker/qualified solver answers declared question, receipt bound to source/snapshot/model; existing reason maintenance handles support, conflict and revision; consumer exercises separate authority. Hard checks cannot be traded against score. Model-free route retained. Keep speculative simulation separate from observed source, authorization and remediation. A probabilistic service may be considered only when explicit consumer question, joint model, calibration/meaning, uncertainty and evidence requirements justify it. No performance-based library competition, autonomous planner or graph mutation. No new namespace or production architecture mandated.

## 7. MF delta, deferrals and stop

Three new PENDING candidates MF-A-0108..0110: finite strict ascent/local optimum qualification; overlapping proof-event probability and joint assumptions; probability-one versus universal validity. Reuse MF-A-0007 global penalty bound, MF-A-0001/0002, 0005/0006, 0014/0023/0025/0028, 0038, 0042/0069/0070/0079, 0087/0098/0102/0103 rather than reallocate generic ranking, belief or authority records. 107 prior active and 452 historical groups unchanged. Existing MF-32-04/06/11/15/16 preserved. All proof sketches and replay are bounded research, no independent qualification.

MRB-008 broader relaxation/dynamics, CRB-006 advanced learning/planning and cognition remain deferred. MRB-004 calibration/joint probabilistic modeling conditional on consumer need, MRB-010 actual source, encoding, solver/receipt and consumer correspondence pending; CRB-005 live LLM profile remains deferred. No actual producer/solver caller census or proof of conformance, no essential obligation waived. No new official OI or production changes.

**ACCEPTED_WITHIN_SCOPE:** three targeted sources, five LS methods, 12 base + 12 perturbations, 22 mock proposals, 24/24 expected rows, one executed configuration, paper-only probabilistic comparison; three PENDING MF candidates. No training, live model, external solver, independent proof qualification or implementation readiness. S12 next on owner continuation; stop at S10.
