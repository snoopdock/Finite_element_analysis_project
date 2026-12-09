# S08-LR1 / B1 — Open-world epistemic representation and provenance

**Date:** 2026-12-09. **Disposition:** ACCEPTED_WITHIN_SCOPE — bounded research-only core/B1; B2 maintenance and B3 revision remain pending. Owner authorized R5 continuation, ScholarGPT LS2/4/5/8/9, small source selection and later mathematical qualification. Baseline main abc382cb14b0356c5b68bc2904aeabe862e680b4. No production implementation, new graph/ledger, dependencies, official OI dispositions or S00 acceptance. No claim of current repository code behavior. S08 core counts as one main/reading unit, annex reading units separate. 

## 1. Selection and evidence manifest
Retain three R5 sources (U19, U22, Reiter), no replacement. Targeted ScholarGPT OpenAlex queries 2026-12-09: "Corcoran Hamid Investigating Knowledge and Opinion" (first 5 of reported 447, exact W1497294290); "McArthur Reasoning about knowledge and belief a survey" (first 5 of 3311, no exact); "Reiter On Closed World Data Bases" (first 5 of 3564, no exact). Resolve latter two via known DOI lookups: W2069931826 and W2105486835 respectively. Reported search counts are not screened unique publications. Exclude related papers; no general literature expansion. U23/U25/U26 and PE-23 background remain references, not extra core reading; PROV-DM/Green lineage obligation inherited from packet, not new source examination.

| Source ID | Bibliography | Evidence inspected |
|---|---|---|
| S08-R01 | John Corcoran and Idris Samawi Hamid (2014), Investigating Knowledge and Opinion, The Road to Universal Logic I, pp95–126 published, [DOI](https://doi.org/10.1007/978-3-319-10193-4_5); U19; [PE-25](primary-examination/PE-25-U19-investigating-knowledge-and-opinion.md). | Exact mounted CORIKA.1.pdf, 395394 bytes, 48 preprint pages, SHA256 dc8b34a3fd9f6a9e6da343e183d76cc08af425250f3e781f5dc1c919ef0d2ed1 matches U19 and PE-25. Layout extraction, targeted pp1–9 and 34–37; p8 rendered/inspected. Prior complete PE reused, no new whole-paper reread; external edition not collated. |
| S08-R02 | Gregory L. McArthur (1988), Reasoning about knowledge and belief: a survey, Computational Intelligence 4(3),223–243, [DOI](https://doi.org/10.1111/j.1467-8640.1988.tb00278.x); U22; [PE-07](primary-examination/PE-07-U22-reasoning-about-knowledge-and-belief.md). | Exact Library title Reasoning about knowledge and belief_ a survey .pdf, 2832836 bytes as returned. Raw materialization denied; no new local hash. Direct source chunks pp223–224,232–234,236–237,239 and conclusion reopened; page images pp233/234 and other selected pages inspected in Library. Prior PE-07 full analysis reused. OCR/extraction symbols imperfect; no new whole-text collation. |
| S08-R03 | Raymond Reiter, On Closed World Data Bases, UBC TR-77-16, October 1977, [report record](https://www.cs.ubc.ca/tr/1977/tr-77-16), [18-page report](https://www.cs.ubc.ca/sites/default/files/tr/1977/TR-77-16.pdf); 1978 chapter Logic and Data Bases pp55–76 [DOI](https://doi.org/10.1007/978-1-4684-3384-5_3). | Full extracted report text §§1–6, cover and references available; targeted definitions, examples and theorems §§2–5. Web screenshots of physical indices7,14,15 failed. Negation bars and symbols lost in extraction; reconstruct from surrounding prose, not verbatim equations. No byte hash, no chapter collation. Report explicitly omits proofs (printed p2); our finite proof sketches not reproduction of original proofs. |

## 2. S08-R01 — Corcoran/Hamid: LS2, LS4, LS5, LS8, LS9
**LS5 argument map:** abstract/preliminaries → strict cognition and wider factive knowledge → spectra of certainty/certitude → understanding and metaknowledge → truth and knowledge → beliefs/disbeliefs and dated acts → other knowledge types and background. S08 focuses on preliminaries, acquisition and beliefs/disbeliefs; PE-25 supplies broader examination.
**LS4:** belief as attitude distinct from propositional content; knowledge/opinion complementary relative to holder, time and criterion. Strict cognition requires understanding and personally marshalled adequate evidence. Truth and belief together insufficient for knowledge. Attitudinal event distinct from content and statement; renewed judgment about same proposition may be a new event. Non-belief is not disbelief; authors assume bivalent propositions, not exhaustive attitudes. Their probable knowledge is still factive, not a probability score (pp8–9). Their credence means groundless true belief, not standard numeric credence. No transfer of human cognition claims to AI.
**LS2:** (1) Does same proposition imply same belief episode? No; pp3,35 distinguish holders and acquisition times. (2) Does lack of belief imply belief in falsity? No; p34 explicitly admits unconsidered or undecided propositions. (3) Can a repository mark knowledge merely from correct content or confident assertion? No under their criterion; our engine must specify independently checked evidence and authority, not claim actual cognition.
**LS8:** p8 render confirms probable knowledge/credence terminology, pp4–5 confirm holder-relative partition and factivity; p34–36 acquisition and statement distinction. Their view about timeless propositions and strict knowledge being nontransferable is philosophical, not a theorem about software. Preserve PE-25's existing mathematical partition and provenance, do not reclassify testimony as truth. Source's bivalence is an assumption, not forced on epistemic ledger. No cognitive or empirical replication.
**LS9:** holder/time/criterion fixed for partition, distinct truth and attitude, resolved content and evidence sufficiency criterion; no inference from absence of attitude record to actual absence of attitude. Explicit suspension differs from unrecorded. Acquisition history immutable with appended corrections; current eligibility separate.
**Extraction:** MF-A-0023/24; contextual clarification of MF-25-01/04 and MF-A-0014. Candidate coding guidelines: don't merge holders, don't overwrite history, require evidence distinct from statement and decision.

## 3. S08-R02 — McArthur: LS2, LS4, LS5, LS8, LS9
**LS5:** language/semantics and efficiency criteria → possible-world models and omniscience → modal versus first-order language → limited inference (situations, belief cells, sentence semantics) → believing only → open issues. Targeted pp223–224,232–239, conclusion excerpts.
**LS4:** ideal implicit consequence differs from explicit base and actually computed proofs. Situation-based accounts allow incomplete/conflicting support; cells restrict combination; syntactic/deduction accounts specify rules. Believing only adds a closure/introspection assumption not entailed by recording a base. Survey's two support relations motivate a pair of evidence indicators; our four-state ledger does not adopt its full connective semantics.
**LS2:** (1) Is stopping an S5 prover equivalent to specifying a weak logic? No: cutoff is a procedure outcome, not a declared proof calculus. (2) Can contradictory data be stored without licensing all claims? Yes at ledger level by separate signs and no automatic rule application; actual nonexplosive inference requires a specified calculus or conflict isolation. (3) Does a finite explicit base identify all implicit beliefs? Only under specified rule/semantic closure and relevant completeness assumptions; no general omniscience or introspective access.
**LS8:** p233 explicitly contrasts timeout and weaker logic. Qualify author's suggestion that truncated prover is complete for another logic: no guarantee of a stable structural consequence relation without defining it; arbitrary time-dependent output may vary. P234 supports two separate relations; source cautions weak tautological entailment lacks general material modus ponens, p237 cells address combination, p239 deduction model uses initial set/rules. Exact complexity/modal metatheorems not independently checked; historical survey, no claim of present-day best logic or empirical performance. Distinguish evidence pair from object truth, from MF-A-0012 model-set status (empty consistent-model set not BOTH).
**LS9:** fixed formula language, rules, checker and scope, soundness assumption, resource and stop contract; alternative models may not preserve operations or nested beliefs. No assumption one logic gives all adequate reasoning or that a conflict flag proves absence of explosion.
**Extraction:** MF-A-0023/25, related to scoped context MF-A-0024. Deferred MRB-001/006/CRB-001; no modal solver, signed object logic or default expansion implemented.

## 4. S08-R03 — Reiter: LS2, LS4, LS5, LS8, LS9
**LS5:** OWA/CWA introduction → typed query language and definite/indefinite minimal answers → negative completion → relational query operations → consistency/Horn condition → summary.
**LS4:** OWA admits knowledge gaps; CWA augments theory with negatives of positive ground atoms not derivable. This is stronger than absence from explicit rows, and distinct from unsuccessful bounded proof search. Minimal indefinite answer represents disjunctive alternatives, not a list of individually established tuples. Consistent completion permits certain set operations; quantifier order matters. Horn consistency theorem is conditional, not a completeness certificate for observed world.
**LS2:** (1) Can a missing row mean false with incomplete source coverage? No: a true but unrecorded item defeats complement. (2) Can CWA make consistent information inconsistent? Yes: p∨q, neither atom entailed, completion adds ¬p and ¬q. (3) Does logical consistency of Horn completion establish correctness against repository or scientific world? No: consistency is internal, requires evidence completeness/authority to use default negative fact externally.
**LS8:** §§3/5 distinguish not derivable from not explicit; Example5.1 yields inconsistent completion; Theorem5.1 assumes consistent Horn DB, Theorem5.2 concerns negative-clause irrelevance to retrieval under consistency, not permission to skip integrity checking. §4 Theorems4.1/4.2 specify conditions on disjunction/conjunction and complement including quantifier-free and consistency limits; Example4.3 distinguishes existential negative from negated existential. Example4.1 disjunction can be entailed without either atom entailed. Our finite propositional intersection-model criterion and Horn least-model proof sketches specialize source result and p16 semantic observation; do not claim first-order theorem verification. Report states proofs omitted. Text extraction loses negation marks and example numbering; screenshots failed; no confirmed print-error adjudication. Source report's claims about broad application appropriateness are not repository evidence.
**LS9:** fixed language, typed domain and query class, derivability vs proof failure, complete positive scope for extensional negative use, consistent theory for CWA guarantee; theory-relative model truth not source-domain completeness. No equality/unnamed-object generalization, no global closure. 
**Extraction:** MF-A-0026..0029. Later S03/S03-I use exact finite profile; advanced general CWA/quantified query semantics deferred, necessary finite proofs retained.

## 5. S08/B1 bounded qualitative research contract
A proposition p is not its occurrence, assertion, attitude, evidence receipt or admission. Declare query key k=(holder,context,version,consequence profile,claim) (exact equality for this pilot only). Store separate signed evidence history with stable receipt and origin IDs, source snapshot and check/authority/currentness dispositions; source grounding remains MF-A-0014. A scoped view includes only applicable, currently eligible, checked receipts with matching key. Record explicit attitudes (believe/disbelieve/suspend/unrecorded) separately; do not infer attitude from evidence pair or unrecorded as actual absence. Conflicting attitudes/receipts may remain recorded without asserting human psychological model. Four-state information pair:
| positive support | negative support | status |
|---|---|---|
| 0 | 0 | NEITHER |
| 1 | 0 | POS_ONLY |
| 0 | 1 | NEG_ONLY |
| 1 | 1 | BOTH |

These are metadata concerning eligible evidence, not four truth values or four degrees of confidence. Conflict quarantine forbids automatic admission of either sign in this bounded decision policy; does not itself prove a full nonexplosive inference calculus. Keep unrelated query unknown absent receipts; future S03 rules must specify actual conflict isolation and soundness. A classical empty model family is inconsistency of semantic profile, not a positive and negative checked witness; MF-A-0012 remains distinct. Distinguish explicit negative receipt, closure-derived negative (separate source/derivation/authority type), missing evidence, unsupported candidate, suspended commitment, stale evidence and failed search.

Execution stop (complete/failed/cutoff), coverage, applicability, freshness, authority, attitude and decision are separate axes. COMPLETE means execution termination here, not automatic saturation/domain coverage. Even on cutoff a sound checked positive witness can remain in ledger; conservative pilot HOLD until required completeness/coverage/authority conditions, not a universal rule that positive proof needs exhaustive search. Gate outputs CANDIDATE_POS/CANDIDATE_NEG, QUARANTINE or HOLD, none is external truth or production action. No score overrides hard gate. Independent receipt and coverage validation are stipulated inputs in pilot, not implemented or proved; need domain verification at later stage. For unknown with no coverage, return neither/cutoff cause and HOLD, not false; no mandatory repeated search. Inapplicable/stale/unauthorized input excluded from active view while history retained. Cross-scope transfer requires explicit warranted mapping, not implemented. 
**Local closure only:** for finite U and actual P⊆U, require checked current authorized certificate that retrieved A=P for exact scope and profile (not merely all visited nodes or a completed query). Only then complement U∖A may supply derived negative in U. For deductive CWA additionally specify complete derivability and consistency; F11 disjunction prevents unsafe global completion. In F12 certificate is stipulated, not tested against real world; receipt construction is illustrative after guard, not a general certificate issuer.
**Lineage:** fixed r AND (a OR b), two complete supports {r,a},{r,b}. A shared root must be retained for either; no statistical independence from separate occurrence IDs. Retraction loses current support, does not create refutation. Eight deletion checks reused in B2, no extra annex work. Full reason maintenance, rule changes, support restoration and actual revision choice stay B2/B3.
**Numerical decision:** No selected initial consumer in S08 requires a numerical epistemic model; qualitative signed evidence is adequate for these finite status/lineage discriminators only. Probability/credal/ranking not rejected forever. Preserve MF-A-0005/6 and MRB-003/004; revisit if S09/S10 or other consumer establishes need. Do not equate neither with 0 or 0.5 probability, or conflict with average.
**Potential transfer:** Audit: a missing edge or failed search does not show code relation false; an exact scoped inventory certificate could support restricted absence claim. Scientific Supervisor: conflicting experimental records remain tied to instrument/model/version, independent validation and domain authority, not average into truth. Graph Engine provides representation/operation, no epistemic authority. Examples hypothetical, not repository findings.

## 6. Executed finite reference checks
16 status/coverage/failure fixtures (12 core +4 isolation controls); all 8 deletions of fixed shared lineage. Counts 16+8=24 heterogeneous outer cases. Source-specific analytic arguments not extra fixture suites. All pass. Exact Booleans and equality, no randomness or numerical tolerance. One hand-authored research checker and separate Boolean/support-list evaluation for lineage; no independent third-party oracle, no actual model solver or graph/backend/CI. F11/F12 enumerate four possible valuations only as nested examples, no general CWA theorem verified. All tests are illustrative, not qualification or actual evidence certification. Reproduction code below preserves exact run; not production code.

| Fixture | Discriminator | Result |
|---|---|---|
| F01 | Checked positive support only | PASS |
| F02 | Checked explicit negative only | PASS |
| F03 | No evidence in complete declared search | PASS |
| F04 | Both signs in same scope, unrelated claim stays unknown | PASS |
| F05 | Failed proof does not create negative support | PASS |
| F06 | Cutoff retains verified partial witness, not complete result | PASS |
| F07 | Inapplicable query cannot borrow otherwise checked support | PASS |
| F08 | Stale evidence remains history, not active support | PASS |
| F09 | Authority separate from verified support | PASS |
| F10 | Suspended attitude differs from unrecorded commitment | PASS |
| F11 | Invalid CWA and indefinite disjunction; incomplete certificate refuses | PASS |
| F12 | Scoped completeness licenses local negative; consistent Horn example | PASS |
| F13 | Holder isolation | PASS |
| F14 | Context isolation | PASS |
| F15 | Snapshot/version isolation | PASS |
| F16 | Profile isolation | PASS |

| Deleted roots | Positive survives | Open-world status | Result |
|---|---|---|---|
| none | yes | POS_ONLY | PASS |
| r | no | NEITHER | PASS |
| a | yes | POS_ONLY | PASS |
| r,a | no | NEITHER | PASS |
| b | yes | POS_ONLY | PASS |
| r,b | no | NEITHER | PASS |
| a,b | no | NEITHER | PASS |
| r,a,b | no | NEITHER | PASS |

```javascript
// S08/B1 finite research reference. Not production implementation or formal qualification.
const assert=(x,m)=>{if(!x)throw Error(m)};
const key={holder:"A",context:"c",version:"v1",profile:"P",claim:"p"};
const fields=Object.keys(key);
const same=(a,b)=>fields.every(k=>a[k]===b[k]);
const receipt=(id,sign,patch={})=>({id,sign,...key,checked:true,current:true,authorized:true,...patch});
const assess=(history,q=key,options={})=>{
  const {stop="COMPLETE",coverage=true,applicable=true,authority=true,attitude="UNRECORDED"}=options;
  const scoped=history.filter(e=>same(e,q));
  const eligible=scoped.filter(e=>e.checked&&e.current&&e.authorized&&applicable);
  const pos=eligible.filter(e=>e.sign==="+").map(e=>e.id),neg=eligible.filter(e=>e.sign==="-").map(e=>e.id);
  const state=pos.length?(neg.length?"BOTH":"POS_ONLY"):(neg.length?"NEG_ONLY":"NEITHER");
  // Deliberately conservative policy: admissibility not truth or logical completeness.
  const decision=state==="BOTH"?"QUARANTINE":
    stop!=="COMPLETE"||!coverage||!applicable||!authority||attitude==="SUSPENDED"?"HOLD":
    state==="POS_ONLY"?"CANDIDATE_POS":state==="NEG_ONLY"?"CANDIDATE_NEG":"HOLD";
  return {state,decision,attitude,pos,neg,stop,coverage,historyCount:history.length};
};
const matches=(x,s,d)=>x.state===s&&x.decision===d;
const models=[0,1,2,3]; // p bit 1, q bit 2; 0 = neither in classical valuation.
const cwa=(K)=>{assert(K.length,"empty model family");const m=K.reduce((a,b)=>a&b,3);return {m,consistent:K.includes(m),closed:K.filter(v=>v===m)}};
const localNegative=(cert,query)=>same(cert,query)&&cert.authorized&&cert.current&&cert.complete&&cert.checked&&cert.applicable&&cert.universe.includes(query.claim)&&!cert.positives.includes(query.claim);
const cert={...key,authorized:true,current:true,complete:true,checked:true,applicable:true,universe:["p","q"],positives:["q"]};
const plus=receipt("e+","+" ),minus=receipt("e-","-");
const cases=[
["F01","Checked positive support only",()=>matches(assess([plus]),"POS_ONLY","CANDIDATE_POS")],
["F02","Checked explicit negative only",()=>matches(assess([minus]),"NEG_ONLY","CANDIDATE_NEG")],
["F03","No evidence in complete declared search",()=>matches(assess([]),"NEITHER","HOLD")],
["F04","Both signs in same scope, unrelated claim stays unknown",()=>matches(assess([plus,minus]),"BOTH","QUARANTINE")&&matches(assess([plus,minus],{...key,claim:"q"}),"NEITHER","HOLD")],
["F05","Failed proof does not create negative support",()=>matches(assess([receipt("failed","-",{checked:false})],key,{stop:"FAILED"}),"NEITHER","HOLD")],
["F06","Cutoff retains verified partial witness, not complete result",()=>{const x=assess([plus],key,{stop:"CUTOFF",coverage:false});return matches(x,"POS_ONLY","HOLD")&&x.pos[0]==="e+"}],
["F07","Inapplicable query cannot borrow otherwise checked support",()=>matches(assess([plus],key,{applicable:false}),"NEITHER","HOLD")],
["F08","Stale evidence remains history, not active support",()=>{const x=assess([receipt("old","+",{current:false})]);return matches(x,"NEITHER","HOLD")&&x.historyCount===1}],
["F09","Authority separate from verified support",()=>matches(assess([plus],key,{authority:false}),"POS_ONLY","HOLD")&&matches(assess([receipt("bad","+",{authorized:false})]),"NEITHER","HOLD")],
["F10","Suspended attitude differs from unrecorded commitment",()=>{const a=assess([plus],key,{attitude:"SUSPENDED"}),b=assess([plus]);return a.state===b.state&&a.attitude!==b.attitude&&a.decision==="HOLD"&&b.decision==="CANDIDATE_POS"}],
["F11","Invalid CWA and indefinite disjunction; incomplete certificate refuses",()=>{const K=models.filter(v=>v!==0);const a=cwa(K);return K.every(v=>!!(v&1)||!!(v&2))&&!K.every(v=>!!(v&1))&&!K.every(v=>!!(v&2))&&a.m===0&&!a.consistent&&!localNegative({...cert,complete:false},key)&&!localNegative(cert,{...key,claim:"z"})}],
["F12","Scoped completeness licenses local negative; consistent Horn example",()=>{const K=models.filter(v=>!(v&1)||!!(v&2));const a=cwa(K);return a.consistent&&a.m===0&&a.closed.length===1&&localNegative(cert,key)&&!localNegative({...cert,positives:["p","q"]},key)&&!localNegative({...cert,version:"v0"},key)&&matches(assess([receipt("cwa:-p","-")]),"NEG_ONLY","CANDIDATE_NEG")}],
["F13","Holder isolation",()=>matches(assess([plus,receipt("other","-",{holder:"B"})]),"POS_ONLY","CANDIDATE_POS")],
["F14","Context isolation",()=>matches(assess([plus,receipt("other","-",{context:"d"})]),"POS_ONLY","CANDIDATE_POS")],
["F15","Snapshot/version isolation",()=>matches(assess([plus,receipt("other","-",{version:"v0"})]),"POS_ONLY","CANDIDATE_POS")],
["F16","Profile isolation",()=>matches(assess([plus,receipt("other","-",{profile:"Q"})]),"POS_ONLY","CANDIDATE_POS")]
];
const results=cases.map(([id,name,test])=>({id,name,pass:test()}));
// Eight subsets of deleted roots, fixed complete lineage r AND (a OR b).
// Distinct evaluator: existence of a retained complete listed support, vs Boolean expression.
const roots=["r","a","b"], supports=[["r","a"],["r","b"]];
const lineage=Array.from({length:8},(_,mask)=>{
  const deleted=roots.filter((_,i)=>mask&(1<<i)),R=new Set(roots.filter(x=>!deleted.includes(x)));
  const formula=R.has("r")&&(R.has("a")||R.has("b"));
  const oracle=supports.some(s=>s.every(x=>R.has(x)));
  const state=assess(formula?[receipt("lineage","+")]:[]).state;
  return {deleted:deleted.join(",")||"none",survives:formula,state,pass:formula===oracle&&state===(formula?"POS_ONLY":"NEITHER")};
});
assert(results.every(x=>x.pass)&&lineage.every(x=>x.pass),"fixture failure");

console.log({results,lineage});
```

## 7. MF delta, deferrals and closure
Eight additions MF-A-0023..0030 in [formal candidate register](primary-examination/MF-formal-candidates.md) revision 4, total 30 PENDING. 452 legacy groups and 22 prior atomic records preserved; no independent mathematical qualification or promotion. Maintain existing factivity partition MF-25-01/04, earlier model-relative MF-A-0012, provenance MF-A-0014, closure MF-A-0002/0019 and support MF-A-0003. New records have explicit settings/statements, sketches/witnesses, provenance, dependencies, limits and future correspondence tasks. No duplicate atomization of full modal/AGM/ATMS theory. Existing MRB-001/003/004/005/006 and CRB-001/005 cover higher expressivity, quantitative representation and empirical cognition; add scope-specific deferred checkpoint (no new package). Necessary scoped proof/grounding not waived.
**ACCEPTED_WITHIN_SCOPE**: S08 core/B1 conceptual distinctions, conservative qualitative pilot and 24 bounded checks, eight candidates, documented evidence limitations. No general CWA applicability, actual evidence checker, repository code conformance or proof qualification. U22 raw access blocked, recovered selected actual Library text and images; Reiter screenshots failed, extracted report read with notation caveat; no publication collation. B2/B3 untouched except shared handoff record. Next R5 dependency step S03-I/I1 (then S03/I2), only upon owner continuation. S00/implementation remain separate. No further work started.
